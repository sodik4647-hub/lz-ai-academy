import json
from decimal import Decimal as D
from pathlib import Path
import unittest
from quote import quote


def basic():
    return {"tasks":[{"name":"Этап","hours":"0.25","rate":"10.02"}]}


class TestQuote(unittest.TestCase):
    def test_sample(self):
        sample = json.loads((Path(__file__).parent/"example.json").read_text(), parse_float=D)
        result = quote(sample)
        self.assertEqual([result[k] for k in ("labor","costs","reserve","total","deposit","due")],
                         ["14500.00","500.00","1450.00","16450.00","4935.00","11515.00"])

    def test_cents_and_balance(self):
        r = quote(dict(basic(), deposit_pct=50))
        self.assertEqual((r["total"],r["deposit"],r["due"]),("2.51","1.26","1.25"))

    def test_errors(self):
        for invalid in [dict(basic(),reserve_pct=-1),dict(basic(),deposit_pct=101),
                        dict(basic(),costs="Infinity"), dict(basic(),costs=True),dict(basic(),costs="0.001"),{"tasks":[]}]:
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                quote(invalid)
    def test_full_deposit(self):
        r = quote(dict(basic(), costs="3.21",deposit_pct=100))
        self.assertEqual(r["due"],"0.00")
