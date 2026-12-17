import unittest
from utm import compose, inspect_url, parts
from urllib.parse import parse_qsl, urlsplit

TAGS = dict(source="threads", medium="social", campaign="новое меню")


class TestUTM(unittest.TestCase):
    def test_roundtrip(self):
        u = compose("https://cafe.example/menu?x=1&x=2&UTM_Source=old&utm_content=old#tea", TAGS)
        self.assertEqual(urlsplit(u).fragment, "tea")
        self.assertEqual(parse_qsl(urlsplit(u).query)[:2], [("x", "1"), ("x", "2")])
        r = inspect_url(u)
        self.assertEqual(r["missing"] + r["repeated"], [])
        self.assertEqual(r["tags"]["campaign"], ["новое меню"])
        self.assertEqual(r["tags"]["content"], [])
    def test_diagnostics(self):
        r = inspect_url("https://sample.example?utm_source=a&utm_source=b&utm_medium=")
        self.assertEqual(r["missing"], ["medium", "campaign"])
        self.assertEqual(r["repeated"], ["source"])
    def test_invalid_urls(self):
        for u in ("javascript:void(0)", "https://u:p@c.example", "https://x.example:90000", "https://x.example/a b", "/relative"):
            with self.subTest(u=u), self.assertRaises(ValueError):
                parts(u)
    def test_whitespace_tags(self):
        with self.assertRaises(ValueError):
            compose("https://example.test", dict(TAGS, source=" "))
