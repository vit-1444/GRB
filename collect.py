"""Discover leads only. No inference about actions or causality."""
from email.utils import parsedate_to_datetime
from gzip import GzipFile
from io import BytesIO
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from grb import read, dump, Path, source, instant


def parse(xml, publisher, models):
    if xml.startswith(b"\x1f\x8b"):
        with GzipFile(fileobj=BytesIO(xml)) as stream:
            xml = stream.read(4000001)
    if len(xml)>4000000 or b"<!DOCTYPE" in xml.upper():
        raise ValueError("Invalid feed")
    root = ET.fromstring(xml)
    for item in root.findall(".//item")+root.findall("{*}entry"):
        title = item.findtext("{*}title","").strip()
        link = item.find("{*}link")
        if link is None:
            continue
        url = (link.get("href") or link.text or "").strip()
        try:
            source(url)
        except ValueError:
            continue
        raw = item.findtext("{*}pubDate") or item.findtext("{*}published")
        stamp = None
        if raw:
            try:
                stamp = instant(raw).isoformat()
            except ValueError:
                try:
                    stamp = instant(parsedate_to_datetime(raw).isoformat())
                    stamp = stamp.isoformat()
                except (TypeError, ValueError, OverflowError):
                    pass
        body = title+" "+(item.findtext("{*}description") or item.findtext("{*}summary") or item.findtext("{*}content",""))
        for model in models:
            if any(x.casefold() in body.casefold() for x in [model["name"],*model.get("aliases",[])]):
                yield dict(model=model["name"],title=title,url=url,publisher=publisher,
                           vendor=None,published=stamp,occurred=None,quote=None,
                           category=None,evidence=None,points=None,status="pending")


def main():
    queue = read("data/queue.json")
    seen = {(e["model"],e["url"]) for e in queue+read("data/events.json")}
    feeds = read("config.json")["feeds"]
    success = 0
    for publisher, url in feeds.items():
        try:
            source(url)
            for attempt in range(2):
                try:
                    with urlopen(Request(url,headers={"User-Agent":"GRB/1.0 RSS reader"}),timeout=20) as f:
                        leads = list(parse(f.read(4000001),publisher,read("data/models.json")))
                    break
                except (ET.ParseError, OSError):
                    if attempt:
                        raise
            success += 1
            print(publisher,len(leads))
            for row in leads:
                key = row["model"],row["url"]
                if key not in seen:
                    queue.append(row)
                    seen.add(key)
        except Exception as exc:
            print("::warning::Feed unavailable",publisher,type(exc).__name__)
    if not success:
        raise SystemExit("No feeds accessible")
    Path("data/queue.json").write_text(dump(queue),encoding="utf8")


if __name__ == "__main__":
    main()
