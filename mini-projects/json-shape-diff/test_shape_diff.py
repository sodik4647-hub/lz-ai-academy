from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess, sys, unittest
from shape_diff import compare, load
ROOT=Path(__file__).parent
class ShapeTests(unittest.TestCase):
    def test_equal_shapes(self): self.assertEqual(compare({"a":[1,2]}, {"a":[3.5]}),[])
    def test_sample(self):
        diff=compare(load(ROOT/"before.json"),load(ROOT/"after.json"))
        self.assertEqual([(r["change"],r["path"]) for r in diff],[("added",'$["items"][*]["available"]'),("types",'$["items"][*]["price"]')])
    def test_mixed(self):
        self.assertEqual(compare([False,3,None],[True])[0]["before"],["boolean","null","number"])
    def test_absence_vs_null(self):
        self.assertEqual(compare({"x":None},{})[0]["change"],"removed")
    def test_literal_keys(self):self.assertNotEqual(compare({"a.b":1},{"a":{"b":1}}),[])
    def test_cli_ci(self):
        p=subprocess.run([sys.executable,str(ROOT/"shape_diff.py"),str(ROOT/"before.json"),str(ROOT/"after.json"),"--check"],capture_output=True)
        self.assertEqual(p.returncode,1)
    def test_ambiguous_object_and_nonstandard(self):
        with TemporaryDirectory() as t:
            p=Path(t)/"sample"
            for bad in ['{"x":1,"x":2}','[NaN]','{']:
                p.write_text(bad)
                with self.assertRaises(ValueError):load(p)
