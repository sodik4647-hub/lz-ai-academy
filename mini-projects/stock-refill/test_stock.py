import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from stock import COLUMNS, plan

HEADER = ','.join(COLUMNS)+'\n'
HERE = Path(__file__).parent


def run(row): return plan(io.StringIO(HEADER+row+'\n'), 7)


class StockTests(unittest.TestCase):
    def test_examples(self):
        with (HERE/'inventory.csv').open(encoding='utf-8') as f: rows=plan(f, 7)
        self.assertEqual([(r['sku'],r['packs'],r['units']) for r in rows],[('CUP250',8,400),('LID250',4,200)])

    def test_equality_and_fractional_demand(self):
        r=run('A,Item,4,0,0,1.5,2,1,6')[0]
        self.assertEqual((r['available'],r['packs']), (4,2))

    def test_backorder_and_receipts(self):
        self.assertEqual(run('A,Item,0,5,0,0,0,0,2')[0]['units'], 6)
        self.assertEqual(run('A,Item,0,5,10,0,0,0,2'), [])

    def test_validation(self):
        for row in ('A,Item,4,0,0,1.5,2,1,0','A,Item,4,0,0,-1,2,1,6','A,Item,4,0'):
            with self.subTest(row=row), self.assertRaises(ValueError): run(row)
        with self.assertRaises(ValueError): run('A,X,1,0,2,1,0,1,1\nA,Y,1,0,2,1,0,1,1')

    def test_cli_json(self):
        res=subprocess.run([sys.executable,HERE/'stock.py',HERE/'inventory.csv','--json'],capture_output=True,check=True)
        self.assertEqual(json.loads(res.stdout)[0]['packs'],8)


if __name__ == '__main__': unittest.main()
