"""GRB static publisher. Run from repository root with Python 3.11+."""
import argparse
import csv
import hashlib
import json
import sqlite3
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlsplit


def read(path):
    return json.loads(Path(path).read_text(encoding="utf8"))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def instant(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        raise ValueError("Time zone required")
    return dt.astimezone(timezone.utc)


def source(value):
    u = urlsplit(value)
    if u.scheme != "https" or not u.hostname:
        raise ValueError(value)


def inputs():
    cfg = read("config.json")
    return dict(config=cfg, rules=read(f"rules/{cfg['rules']}.json"),
                models=read("data/models.json"), events=read("data/events.json"))


def calculate(data):
    cfg, r = data["config"], data["rules"]
    vendors = cfg["vendors"]
    if not vendors or len(set(vendors)) != len(vendors) or cfg["rules"] != r["version"]:
        raise ValueError("Invalid panel or version")
    last = 0
    for limit, weight in r["hours"]:
        if limit <= last or not 0 <= weight <= 1:
            raise ValueError("Invalid time bands")
        last = limit
    if min(r["base"].values()) <= 0 or any(not 0 <= n <= 1 for n in r["evidence"].values()):
        raise ValueError("Invalid weights")
    models = {}
    for m in data["models"]:
        if m["vendor"] not in cfg["domestic"] or m["name"] in models:
            raise ValueError(m)
        source(m["url"])
        instant(m["released"])
        models[m["name"]] = dict(m, scores=dict.fromkeys(vendors))
    rows = []
    for e in data["events"]:
        m = models[e["model"]]
        v = e["vendor"]
        if v not in vendors or e["status"] not in ("pending", "approved", "rejected"):
            raise ValueError(e)
        approved = e["status"] == "approved"
        if approved and not (e.get("reviewer","").strip() and e.get("reviewed_at") and
                             all(e.get(k) and str(e[k]).strip() for k in
                                 ("occurred","published","quote","url","category","evidence"))):
            raise ValueError("Incomplete review")
        if approved:
            instant(e["reviewed_at"])
        if e.get("url"):
            source(e["url"])
        if e.get("published"):
            instant(e["published"])
        base = r["base"][e["category"]] if e.get("category") else None
        cause = r["evidence"][e["evidence"]] if e.get("evidence") else None
        hours = time = points = None
        if e.get("occurred"):
            delta = instant(e["occurred"]) - instant(m["released"])
            hours = delta.total_seconds() / 3600
            time = next((w for h,w in r["hours"] if timedelta() <= delta <= timedelta(hours=h)), 0)
            if base is not None and cause is not None:
                points = round(base * time * cause, 8)
                if approved and 0 <= hours <= last:
                    m["scores"][v] = max(m["scores"][v] or 0, points)
        rows.append(dict(e, hours=hours, time_weight=time, base=base,
                         cause_weight=cause, points=points))
    for m in models.values():
        known = [p for p in m["scores"].values() if p is not None]
        m["coverage"] = len(known)
        m["score"] = round(100 * sum(known) / (len(vendors)*max(r["base"].values())), 2) if known else None
    return dict(config=cfg, rules=r, events=rows, models=sorted(models.values(),
                key=lambda m: -(m["score"] if m["score"] is not None else -1)))


def publish():
    raw = inputs()
    data = calculate(raw)
    key = hashlib.sha256(dump(raw).encode()).hexdigest()[:12]
    archive = Path("history")
    archive.mkdir(exist_ok=True)
    snapshot = archive / (key+".json")
    if not snapshot.exists():
        snapshot.write_text(dump(dict(inputs=raw, result=data,
            created=datetime.now(timezone.utc).isoformat())), encoding="utf8")
    versions = {key:data}
    for path in sorted(archive.glob("*.json"), key=lambda p:read(p)["created"], reverse=True):
        snap = read(path)
        if hashlib.sha256(dump(snap["inputs"]).encode()).hexdigest()[:12] != path.stem or calculate(snap["inputs"]) != snap["result"]:
            raise ValueError(f"Replay failed: {path}")
        versions[path.stem] = snap["result"]
    out = Path("site")
    out.mkdir(exist_ok=True)
    with sqlite3.connect("grb.sqlite") as db:
        for table, fields in [("models","name vendor released score coverage scores url reference"),
                              ("events","model vendor occurred published url reference quote category evidence status reviewer reviewed_at hours base time_weight cause_weight points"),
                              ("queue","model vendor published title url status")]:
            records = read("data/queue.json") if table=="queue" else data[table]
            columns = fields.split()
            db.execute(f"DROP TABLE IF EXISTS {table}")
            db.execute(f"CREATE TABLE {table} ({','.join(columns)})")
            for item in records:
                values = [dump(item[k]) if isinstance(item.get(k),dict) else item.get(k) for k in columns]
                db.execute(f"INSERT INTO {table} VALUES ({','.join('?' for _ in values)})", values)
            if table != "queue":
                with (out/(table+".csv")).open("w",newline="",encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(columns)
                    for row in db.execute(f"SELECT * FROM {table}"):
                        writer.writerow(["'"+x if isinstance(x,str) and x.lstrip().startswith(("=","+","-","@")) else x for x in row])
    (out/"grb.json").write_text(dump(data),encoding="utf8")
    html = Path("template.html").read_text(encoding="utf8")
    (out/"index.html").write_text(html.replace("__DATA__",dump(versions).replace("<","\\u003c")).replace("__CURRENT__",key),encoding="utf8")
    print(key)


if __name__ == "__main__":
    publish()
