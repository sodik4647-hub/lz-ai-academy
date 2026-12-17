import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from env_contract import LIMIT, compare, scan

HERE = Path(__file__).resolve().parent


class EnvTests(unittest.TestCase):
    def parse(self, text):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"test"
            p.write_text(text, encoding="utf-8")
            return scan(p, "fixture")

    def run_files(self, example, actual, *args):
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td)/"example", Path(td)/"actual"
            a.write_text(example, encoding="utf-8")
            b.write_text(actual, encoding="utf-8")
            return subprocess.run([sys.executable, HERE/"env_contract.py", a, b, *args],
                                  capture_output=True, text=True, check=False)

    def test_examples(self):
        report = compare(scan(HERE/"examples/required.env.example", "A"), scan(HERE/"examples/local.fixture", "B"))
        self.assertEqual(report, {"missing":["APP_MODE"], "empty":["CACHE_LABEL"], "extra":["EXPERIMENT"]})

    def test_export_bom_and_comments(self):
        self.assertEqual(self.parse("\ufeffexport A='literal # value' # note\r\nB=  # empty\nC=x#suffix\nD=\"\""),
                         {"A":True, "B":False, "C":True, "D":False})

    def test_cli_no_values_in_any_stream(self):
        r = self.run_files("A=\nZ=", "A=synthetic-value-123\nEXTRA=x", "--json")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(json.loads(r.stdout)["missing"], ["Z"])
        self.assertNotIn("synthetic-value-123", r.stdout+r.stderr)

    def test_strict_opt_in(self):
        self.assertEqual(self.run_files("A=", "A=x\nB=y").returncode, 0)
        self.assertEqual(self.run_files("A=", "A=x\nB=y", "--strict").returncode, 1)

    def test_malformed_and_duplicate_do_not_echo_lines(self):
        for line in ["bad-only-synthetic-value", "A=\"broken-synthetic-value", "A=a\nA=synthetic-value"]:
            r = self.run_files("A=", line)
            self.assertEqual(r.returncode, 2)
            self.assertNotIn("synthetic-value", r.stderr+r.stdout)

    def test_limit(self):
        with self.assertRaisesRegex(ValueError, "МиБ"):
            self.parse("X="+"a"*LIMIT)


if __name__ == "__main__":
    unittest.main()
