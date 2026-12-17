import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from csv_profile import profile

ROOT = Path(__file__).parent
def run(s, **kw): return profile(io.StringIO(s), **kw)

class ProfileTests(unittest.TestCase):
    def test_numeric(self):
        c = run("sum\n1\n2.25\n")["columns"][0]
        self.assertEqual((c["type"], c["unique"]), ("number",2))
    def test_demo_cli(self):
        raw = subprocess.check_output([sys.executable,str(ROOT/"csv_profile.py"),str(ROOT/"demo.csv"),"--json"])
        r = json.loads(raw)
        self.assertEqual(r["rows"],4)
        self.assertEqual((r["columns"][0]["type"],r["columns"][3]["type"]),("text","date"))
        self.assertEqual(r["columns"][1]["top"][0],{"value":"сайт","count":2})
        self.assertEqual(r["columns"][2]["blank"],1)
    def test_empty_header(self):
        with self.assertRaises(ValueError): run("")
    def test_duplicate(self):
        with self.assertRaises(ValueError): run("x, x\n1,2")
    def test_mismatch(self):
        with self.assertRaisesRegex(ValueError,"Строка 2"): run("x,y\n1")
    def test_blank_dates_and_mixed(self):
        c=run("a;b\n ;2025-02-29\n ;2024-02-29\n",delimiter=";",top=0)["columns"]
        self.assertEqual([x["type"] for x in c],["empty","mixed"])
        self.assertEqual(c[0]["blank"],2);self.assertEqual(c[1]["top"],[])
    def test_csv_quotes(self):
        self.assertEqual(run('x,y\n"A,B","multi\nline"\n')["rows"],1)
