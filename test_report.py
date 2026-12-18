import unittest, json
from pathlib import Path

r = json.loads(Path("report.json").read_text())


class Report(unittest.TestCase):
    def test_grain(self):
        keys = ["month"]
        self.assertEqual(len(r), len({tuple(x[k] for k in keys) for x in r}))

    def test_reconciliation(self):
        self.assertTrue(
            sum(x["rows"] for x in r) == 1067371
            and all(x["price"] <= x["rejected"] <= x["rows"] for x in r)
        )

    def test_complete(self):
        self.assertTrue(all(v is not None for row in r for v in row.values()))
