import unittest
from grb import calculate, inputs, instant, timedelta
from collect import parse


class Benchmark(unittest.TestCase):
    def test_gzip(self):
        import gzip
        xml = b"<rss><item><title>test</title><link>https://example.org</link></item></rss>"
        self.assertEqual(len(list(parse(gzip.compress(xml),"sample",self.d["models"]))),1)

    def test_atom(self):
        xml = b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><title>Release</title><link href="https://example.org"/><content>test</content></entry></feed>'
        self.assertEqual(len(list(parse(xml,"sample",self.d["models"]))),1)

    def setUp(self):
        self.d = inputs()
        self.d["models"] = [dict(name="test",vendor=self.d["config"]["domestic"][0],
                                 released="2025-01-01T00:00:00Z",url="https://example.org")]
        self.d["events"] = []

    def add(self,h,**kwargs):
        ts = (instant(self.d["models"][0]["released"])+timedelta(hours=h)).isoformat()
        e = dict(model="test",vendor=self.d["config"]["vendors"][0],occurred=ts,
                 published=ts,quote="test",url="https://example.org",status="approved",
                 reviewer="fixture",reviewed_at=ts,category="strategy",evidence="acknowledged")
        self.d["events"].append({**e,**kwargs})

    def score(self):
        return calculate(self.d)["models"][0]["score"]

    def test_edges(self):
        for h in [-1,0,24,24.001,72,72.001,168,168.001]:
            self.add(h)
        self.assertEqual([e["points"] for e in calculate(self.d)["events"]],[0,10,10,8,8,6,6,0])

    def test_unknown(self):
        self.add(1,status="pending")
        self.add(1,status="rejected")
        self.add(180)
        self.assertIsNone(self.score())

    def test_max(self):
        self.add(0)
        self.add(1)
        self.add(40)
        self.assertEqual(self.score(),round(100/len(self.d["config"]["vendors"]),2))

    def test_panel(self):
        for v in self.d["config"]["vendors"]:
            self.add(1,vendor=v)
        self.assertEqual(self.score(),100)

    def test_zero(self):
        self.add(1,evidence="timing")
        self.assertEqual(self.score(),0)

    def test_review(self):
        self.add(1,reviewer="")
        with self.assertRaises(ValueError):
            self.score()

    def test_weights(self):
        self.add(25,category="price",evidence="direct")
        self.assertEqual(calculate(self.d)["events"][0]["points"],2.8)

    def test_feed(self):
        leads = list(parse(b"<rss><item><title>test</title><link>https://example.org</link></item></rss>",
                           "test",self.d["models"]))
        self.assertEqual(leads[0]["status"],"pending")
        self.assertIsNone(leads[0]["occurred"])
