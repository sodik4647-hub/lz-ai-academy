import json
import subprocess
import sys
import unittest
from itertools import combinations
from pathlib import Path

from case_matrix import candidates, select_pairwise, render

HERE = Path(__file__).resolve().parent


def pairs(rows):
    return {((a,col[a]),(b,col[b])) for col in rows for a,b in combinations(range(len(col)),2)}


class MatrixTests(unittest.TestCase):
    def fixture(self):
        return json.loads((HERE/"examples/checkout.json").read_text(encoding="utf-8"))

    def test_pair_coverage_against_exhaustive(self):
        names, full = candidates(self.fixture())
        selected = select_pairwise(full)
        self.assertEqual(len(full), 18)
        self.assertEqual(pairs(full), pairs(selected))
        self.assertTrue(set(selected) <= set(full))
        self.assertLess(len(selected), len(full))
        self.assertEqual(len(set(selected)), len(selected))
        self.assertEqual(select_pairwise(full), selected)

    def test_one_axis(self):
        _, rows = candidates({"axes":{"device":["phone","tablet"]}})
        self.assertEqual(select_pairwise(rows), rows)

    def test_two_axes_all_pairs_required(self):
        _, rows = candidates({"axes":{"a":["0","1"], "b":["l","r"]}})
        self.assertEqual(set(select_pairwise(rows)), set(rows))

    def test_invalid_specs(self):
        for spec in ({"axes":{"a":["x","x"]}}, {"axes":{"a":["x"]}, "exclude":[{"b":"bad"}]},
                     {"axes":{"a":["x"]}, "exclude":[{"a":"x"}]}, {"axes":{"a":[]}}, {"axes":{}, "wrong":[]},
                     {"axes":{"a":["x\ny"]}}, {"axes":{"a":["x"*81]}}):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                candidates(spec)

    def test_huge_space_rejected(self):
        with self.assertRaisesRegex(ValueError, "1024"):
            candidates({"axes":{i:list("abcd") for i in "abcdef"}})

    def test_escape_markdown(self):
        out = render(["Axis|One"], [("<script>","x")])
        self.assertNotIn("<script>", out)
        self.assertIn("&#124;", out)

    def test_json_cli_and_status(self):
        for flag, mode, n in [([], "pairwise", None), (["--all"], "all", 18)]:
            p = subprocess.run([sys.executable,HERE/"case_matrix.py",HERE/"examples/checkout.json","--json",*flag],
                               capture_output=True,text=True,check=True)
            data = json.loads(p.stdout)
            self.assertEqual(data["mode"],mode)
            self.assertEqual(data["selected"],len(data["cases"]))
            if n:
                self.assertEqual(data["selected"],n)


if __name__ == "__main__":
    unittest.main()
