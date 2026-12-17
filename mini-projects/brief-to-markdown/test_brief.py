from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from brief import build

HERE = Path(__file__).resolve().parent
def example():
    return json.loads((HERE / "example.json").read_text())


class TestBrief(unittest.TestCase):
    def test_questions(self):
        text, count = build(example())
        self.assertIn("Приёмка: Нужно согласовать критерий.", text)
        self.assertIn("## Срок\n\nНе согласован.", text)
        self.assertEqual(count, 3)

    def test_complete(self):
        v = example()
        v["deliverables"] = [v["deliverables"][0]]
        v.update(deadline="15 мая", open_questions=[])
        self.assertEqual(build(v)[1], 0)

    def test_invalid_and_escaped(self):
        with self.assertRaises(ValueError):
            build(dict(example(), deliverabels=[]))
        with self.assertRaises(ValueError):
            build(dict(example(), deliverables=[]))
        self.assertNotIn("<tag>", build(dict(example(), project="<tag>\n## x"))[0])

    def test_cli_wont_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d)/"brief.md"
            args = [sys.executable,HERE/"brief.py",HERE/"example.json","--out",output]
            self.assertEqual(subprocess.run(args, capture_output=True).returncode, 0)
            output.write_text("мой черновик")
            self.assertEqual(subprocess.run(args, capture_output=True).returncode, 2)
            self.assertEqual(output.read_text(), "мой черновик")
