import csv
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


def cli(*args):
    return subprocess.run([sys.executable, HERE / "clean.py", *args], capture_output=True, text=True)


class TestClean(unittest.TestCase):
    def test_audit_fixture(self):
        report = json.loads(cli(HERE / "example.csv").stdout)
        self.assertEqual([report[k] for k in ("input", "kept", "duplicate", "invalid")], [4, 2, 1, 1])
        self.assertEqual(report["issues"][0], {"line": 3, "reason": "duplicate", "first_line": 2})

    def test_export_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "clean.csv"
            self.assertEqual(cli(HERE / "example.csv", "--output", out).returncode, 0)
            original = out.read_bytes()
            self.assertEqual(len(list(csv.reader(original.decode("utf-8-sig").splitlines()))), 3)
            self.assertEqual(cli(HERE / "example.csv", "--output", out).returncode, 2)
            self.assertEqual(original, out.read_bytes())

    def test_format_and_formula(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/"in.csv", Path(d)/"out.csv"
            src.write_text("company;city;email;note\nX;A;x@demo.example;=1+1\nbad;row\n", encoding="utf-8-sig")
            r = cli(src, "--separator", ";", "--output", dst)
            self.assertEqual(json.loads(r.stdout)["issues"][0]["reason"], "wrong_column_count")
            self.assertIn("'=1+1", dst.read_text(encoding="utf-8-sig"))

    def test_bad_header_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            src, dst = Path(d)/"in", Path(d)/"out"
            src.write_text("company,company,email\n")
            self.assertEqual(cli(src, "--output", dst).returncode, 2)
            self.assertFalse(dst.exists())
