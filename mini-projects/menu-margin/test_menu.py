import copy
import json
import subprocess
import sys
import unittest
from pathlib import Path
from menu import price_menu

HERE = Path(__file__).parent
DATA = json.loads((HERE / 'menu.json').read_text(encoding='utf-8'))


class MenuTests(unittest.TestCase):
    def test_batch_and_packaging(self):
        a,b = price_menu(DATA)
        self.assertEqual((a['ingredients'], a['contribution'], a['food_cost_pct'], a['margin_pct']), ('24.00','144.00','13.33','80.00'))
        self.assertEqual(b['contribution'], '178.50')

    def test_negative_contribution(self):
        d = copy.deepcopy(DATA)
        d['dishes'][0]['price'] = 1
        self.assertEqual(price_menu(d)[0]['contribution'], '-35.00')

    def test_bad_values(self):
        for key,val in [('pack_qty',0),('used_qty',True),('pack_price','NaN'),('used_qty','1e-300')]:
            with self.subTest(key=key):
                d = copy.deepcopy(DATA)
                d['dishes'][0]['ingredients'][0][key] = val
                with self.assertRaises(ValueError): price_menu(d)

    def test_cli_json(self):
        result = subprocess.run([sys.executable, HERE/'menu.py', HERE/'menu.json','--json'], capture_output=True, check=True, text=True)
        self.assertEqual(len(json.loads(result.stdout)), 2)


if __name__ == '__main__': unittest.main()
