"""Redacted CLI surface for private H1 cost grid (#16)."""
import contextlib
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from run_h1_cost_study import main
from test_h1_csv_research import data


class H1CostStudyCLITests(unittest.TestCase):
    def args(self, path):
        return ["--csv",str(path),"--asof-utc","2026-01-01T04:00:00Z",
                "--broker","PRIVATE_BROKER","--symbol","EURUSD",
                "--capture-method","PRIVATE_METHOD"]

    def test_redacted_fixed_grid(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"SECRET_RATES.csv"
            path.write_bytes(data())
            output=StringIO()
            with contextlib.redirect_stdout(output):
                rc=main(self.args(path))
            self.assertEqual(rc,0)
            self.assertIn('"holdout_class": "NOT_INDEPENDENT_OOS"',output.getvalue())
            self.assertIn('"cost_price": "0.00020"',output.getvalue())
            self.assertIn('"order_authorized": false',output.getvalue())
            for secret in ("SECRET_RATES","PRIVATE_BROKER","EURUSD","PRIVATE_METHOD",str(path)):
                self.assertNotIn(secret,output.getvalue())

    def test_failure_does_not_print_path(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/"SECRET_BAD.csv"
            path.write_text("invalid")
            output=StringIO()
            with contextlib.redirect_stderr(output):
                rc=main(self.args(path))
            self.assertEqual(rc,2)
            self.assertNotIn("SECRET_BAD",output.getvalue())
            self.assertNotIn(str(path),output.getvalue())
