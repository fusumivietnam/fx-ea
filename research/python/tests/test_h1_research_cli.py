"""Synthetic local CSV research CLI checks; no broker or terminal required."""
import contextlib
from decimal import Decimal
from io import StringIO
from pathlib import Path
import tempfile
import unittest

from run_h1_research import main
from test_h1_csv_research import data


class H1ResearchCLITests(unittest.TestCase):
    def test_private_csv_to_redacted_report(self):
        with tempfile.TemporaryDirectory() as temp:
            csv_file=Path(temp)/"PRIVATE_SECRET_prices.csv"
            csv_file.write_bytes(data())
            stdout=StringIO()
            argv=("--csv",str(csv_file),"--asof-utc","2026-01-01T04:00:00Z",
                  "--broker","PRIVATE_BROKER","--symbol","EURUSD",
                  "--capture-method","MT5 snapshot","--roundtrip-cost-price","0.25")
            with contextlib.redirect_stdout(stdout):
                status=main(argv)
            self.assertEqual(status,0)
            self.assertIn('"net_total_price": "0.75"',stdout.getvalue())
            self.assertIn('"order_authorized": false',stdout.getvalue())
            for term in ("PRIVATE_SECRET","PRIVATE_BROKER","EURUSD",str(csv_file)):
                self.assertNotIn(term,stdout.getvalue())

    def test_invalid_data_does_not_leak_private_path(self):
        with tempfile.TemporaryDirectory() as temp:
            csv_file=Path(temp)/"SECRET_data.csv"
            csv_file.write_bytes(b"invalid")
            stderr=StringIO()
            argv=("--csv",str(csv_file),"--asof-utc","2026-01-01T04:00:00Z",
                  "--broker","SECRET_BROKER","--symbol","EURUSD",
                  "--capture-method","MT5 snapshot","--roundtrip-cost-price","0.25")
            with contextlib.redirect_stderr(stderr):
                status=main(argv)
            self.assertEqual(status,2)
            self.assertNotIn("SECRET",stderr.getvalue())
            self.assertNotIn(str(csv_file),stderr.getvalue())
