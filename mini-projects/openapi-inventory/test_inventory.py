import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openapi_inventory import inventory, render

HERE = Path(__file__).resolve().parent


class InventoryTests(unittest.TestCase):
    def spec(self, paths):
        return {"openapi":"3.0.3", "paths":paths}

    def test_inventory_order_and_skip_extensions(self):
        rows = inventory(self.spec({"/z":{"parameters":[], "head":{}}, "x-foo":{},
                                    "/a":{"post":{}, "get":{}}}))
        self.assertEqual([(r["method"], r["path"]) for r in rows], [("GET","/a"),("POST","/a"),("HEAD","/z")])

    def test_path_refs_fail_instead_of_silent_omission(self):
        for ref in ["#/components/pathItems/A", "https://example.invalid/path.json"]:
            with self.assertRaisesRegex(ValueError, "Path Item"):
                inventory(self.spec({"/a":{"$ref":ref}}))

    def test_markdown_is_inert(self):
        rows = inventory(self.spec({"/ok":{"get":{"summary":"a|b\n<script>[x](z)"}}}))
        output = render(rows)
        self.assertNotIn("<script>", output)
        self.assertNotIn("](z)", output)
        self.assertEqual(len(output.splitlines()), 3)
        self.assertEqual(output.splitlines()[2].count("|"), 6)

    def test_bad_shape(self):
        for doc in [{}, self.spec([]), self.spec({"/a":{"get":{"tags":"wrong"}}}),
                    self.spec({"relative":{"get":{}}})]:
            with self.assertRaises(ValueError):
                inventory(doc)

    def test_cli_and_filter(self):
        result = subprocess.run([sys.executable,HERE/"openapi_inventory.py",HERE/"examples/shop.json",
                                 "--method","POST","--tag","staff","--json"],capture_output=True,text=True,check=True)
        self.assertEqual([r["operationId"] for r in json.loads(result.stdout)], ["itemsCreate"])

    def test_cli_bad_json(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"test.json"
            p.write_text("{}broken", encoding="utf-8")
            r = subprocess.run([sys.executable,HERE/"openapi_inventory.py",p],capture_output=True)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(r.stdout, b"")


if __name__ == "__main__":
    unittest.main()
