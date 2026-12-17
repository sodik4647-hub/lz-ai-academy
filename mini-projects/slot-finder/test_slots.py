import json
import subprocess
import sys
import unittest
from pathlib import Path
from slots import free

HERE=Path(__file__).parent
CFG=json.loads((HERE/'day.json').read_text(encoding='utf-8'))


class SlotsTests(unittest.TestCase):
    def test_half_open_edges(self):
        rows=free(CFG,30,30,0)
        self.assertEqual([x['start'][11:16] for x in rows],['09:00','09:30','10:30','11:00','11:30'])

    def test_buffer_constrains_next_and_existing(self):
        self.assertEqual([r['start'][11:16] for r in free(CFG,45,15,15)],['09:00','10:45','11:00'])

    def test_empty(self):
        self.assertEqual(free(CFG,240,1,0),[])

    def test_dst_and_same_clock_different_instants(self):
        config={'date':'2024-11-03','zone':'America/New_York','open':'00:00','close':'03:00'}
        rows=free(config,60,60,0)
        self.assertEqual([r['start'][11:] for r in rows],['00:00-04:00','01:00-04:00','01:00-05:00','02:00-05:00'])

    def test_invalid_dst_boundaries(self):
        for day,hour in [('2024-11-03','01:30'),('2024-03-10','02:30')]:
            with self.subTest(day=day), self.assertRaises(ValueError):
                free(dict(CFG,date=day,zone='America/New_York',open=hour),45,15,0)

    def test_reject_ambiguous_busy_or_bad_input(self):
        for x in [dict(CFG,busy=[['2027-01-18T10:00','2027-01-18T10:30']]), dict(CFG,open='13:00')]:
            with self.assertRaises(ValueError): free(x,30,10,0)
        with self.assertRaises(ValueError): free(CFG,30,0,0)

    def test_cli_json(self):
        res=subprocess.run([sys.executable,HERE/'slots.py',HERE/'day.json','--json'],capture_output=True,check=True)
        self.assertTrue(json.loads(res.stdout)[0]['start'].endswith('+03:00'))


if __name__ == '__main__': unittest.main()
