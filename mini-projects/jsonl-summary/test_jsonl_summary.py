import io,json,subprocess,sys,unittest
from pathlib import Path
from jsonl_summary import summary
ROOT=Path(__file__).parent
class SummaryTests(unittest.TestCase):
    def test_empty(self):self.assertEqual(summary([])["lines"],0)
    def test_separate_blank_and_bad(self):
        r=summary(io.StringIO('\n{}\n[1]\n{o}\n'))
        self.assertEqual((r["valid"],r["blank"],r["invalid"]),(1,1,2))
        self.assertEqual(r["examples"],[{"line":3,"reason":"not_object"},{"line":4,"reason":"invalid_json"}])
    def test_cap(self):
        r=summary(["{"]*42,examples=2); self.assertEqual(len(r["examples"]),2);self.assertEqual(r["invalid"],42)
    def test_group_type_and_missing(self):
        r=summary(['{"x":true}','{"x":1}','{"x":null}','{"x":"1"}','{}','{"x":{}}'],group="x")["group"]
        self.assertEqual((r["missing"],r["non_scalar"],r["distinct"]),(1,1,4))
    def test_nonstandard(self):self.assertEqual(summary(['{"x":NaN}'])["invalid"],1)
    def test_no_values(self):self.assertNotIn("sensitive-example",json.dumps(summary(['{"x":"sensitive-example"}'])))
    def test_real_cli(self):
        p=subprocess.run([sys.executable,str(ROOT/'jsonl_summary.py'),str(ROOT/'events.jsonl'),'--group','event','--strict'],capture_output=True)
        self.assertEqual(p.returncode,1)
        r=json.loads(p.stdout);self.assertEqual((r["lines"],r["valid"],r["invalid"]),(5,4,1))
        self.assertEqual(r["group"]["top"][0],{"value":"signup","count":2})
