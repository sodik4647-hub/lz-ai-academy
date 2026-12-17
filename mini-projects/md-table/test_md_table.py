import io, sys, subprocess, unittest
from pathlib import Path
from md_table import render
ROOT = Path(__file__).parent
class MarkdownTests(unittest.TestCase):
    def test_right(self):
        result=render(io.StringIO("a,b\nx,2"),right=["b"])
        self.assertIn("| --- | ---: |",result)
    def test_pipes_are_text(self):
        self.assertIn("A &#124; B",render(io.StringIO("x\nA | B")))
    def test_html_and_inline_markup(self):
        out=render(io.StringIO("x\n<em>_x_</em>"))
        self.assertIn("&lt;em&gt;&#95;x&#95;&lt;/em&gt;",out)
    def test_multiline_tsv(self):
        self.assertIn("one<br>two",render(io.StringIO('a\tb\nx\t"one\ntwo"'),"\t"))
    def test_wrong_width(self):
        with self.assertRaisesRegex(ValueError,"Строка 2"):render(io.StringIO('x\na,b'))
    def test_duplicate_and_unknown(self):
        with self.assertRaises(ValueError):render(io.StringIO("x,x"))
        with self.assertRaisesRegex(ValueError,"Неизвестный"):render(io.StringIO("x"),right=["y"])
    def test_cli(self):
        out=subprocess.check_output([sys.executable,str(ROOT/"md_table.py"),str(ROOT/"menu.csv"),"--right","Цена"],encoding="utf-8")
        self.assertIn("| Суп | 220 | Тыква, сливки |",out)
