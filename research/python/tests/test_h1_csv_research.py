"""Synthetic CSV ingestion and research evaluation contract tests (#16)."""
import unittest
from decimal import Decimal as D
from h1_csv_research import load_h1_csv, evaluate_csv, ResearchInputError, CAP_BYTES

HEADER="time_utc,open,high,low,close\n"
ROWS=(
    "2026-01-01T00:00:00Z,10,10,10,10\n"
    "2026-01-01T01:00:00Z,11,12,11,12\n"
    "2026-01-01T02:00:00Z,13,13,13,13\n"
    "2026-01-01T03:00:00Z,14,15,14,15\n"
)

def data(rows=ROWS):
    return (HEADER+rows).encode("utf-8")


class H1CSVResearchTests(unittest.TestCase):
    def test_load_and_evaluate_strict_data(self):
        bars,gaps=load_h1_csv(data(),asof_utc="2026-01-01T04:00:00Z")
        self.assertEqual(len(bars),4)
        self.assertEqual(gaps,0)
        report=evaluate_csv(data(),asof_utc="2026-01-01T04:00:00Z",
                            broker="Demo Broker",symbol="EURUSD",
                            capture_method="MT5 manual export",
                            roundtrip_cost_price=D("0.25"))
        self.assertEqual(report["trade_count"],1)
        self.assertEqual(report["net_total_price"],"0.75")
        self.assertEqual(report["expectancy_price"],"0.75")
        self.assertIsNone(report["profit_factor"])
        self.assertEqual(report["data_provenance"],"DECLARED_UNVERIFIED")
        self.assertEqual(report["snapshot_completeness"],"UNVERIFIED")
        self.assertFalse(report["order_authorized"])
        self.assertEqual(report["release_gate"],"INCONCLUSIVE")
        self.assertNotIn("Demo Broker",str(report))
        self.assertNotIn("EURUSD",str(report))

    def test_bom_and_gap_are_accepted_but_not_complete(self):
        rows=ROWS.replace("2026-01-01T02:00:00Z","2026-01-01T04:00:00Z").replace(
            "2026-01-01T03:00:00Z","2026-01-01T05:00:00Z")
        bars,gaps=load_h1_csv(b"\xef\xbb\xbf"+data(rows),asof_utc="2026-01-01T06:00:00Z")
        self.assertEqual(len(bars),4)
        self.assertEqual(gaps,2)

    def test_forming_last_bar_rejected(self):
        for now in ("2026-01-01T03:00:00Z","2026-01-01T03:59:59Z"):
            with self.subTest(now=now),self.assertRaises(ResearchInputError):
                load_h1_csv(data(),asof_utc=now)

    def test_reject_non_utc_and_malformed_time(self):
        for replacement in ("2026-01-01 00:00:00","2026-01-01T00:00:00+00:00",
                            "2026-01-01T00:30:00Z","2026-13-01T00:00:00Z"):
            with self.subTest(time=replacement),self.assertRaises(ResearchInputError):
                load_h1_csv(data().replace(b"2026-01-01T00:00:00Z",
                                         replacement.encode()),asof_utc="2026-01-01T04:00:00Z")

    def test_reject_duplicate_and_regression(self):
        for replacement in ("2026-01-01T01:00:00Z","2025-12-31T23:00:00Z"):
            with self.subTest(value=replacement),self.assertRaises(ResearchInputError):
                load_h1_csv(data().replace(b"2026-01-01T02:00:00Z",
                                          replacement.encode()),asof_utc="2026-01-01T04:00:00Z")

    def test_reject_invalid_csv_and_prices(self):
        samples=(b"",b"not csv",data().replace(b",13,13,13,13",b",NaN,13,13,13"),
                 data().replace(b",13,13,13,13",b",13,12,13,13"),
                 data().replace(b",13,13,13,13",b",13,13,-1,13"),
                 data().replace(b",13,13,13,13",b",13,13,13,Infinity"),
                 data().replace(b"\n",b"\r\n",1).replace(b"open",b"OPEN",1))
        for sample in samples:
            with self.subTest(sample=sample[:30]),self.assertRaises(ResearchInputError):
                load_h1_csv(sample,asof_utc="2026-01-01T04:00:00Z")

    def test_reject_oversize_and_row_cap(self):
        with self.assertRaises(ResearchInputError):
            load_h1_csv(data()+b"x"*(CAP_BYTES-len(data())+1),
                        asof_utc="2026-01-01T04:00:00Z")
        with self.assertRaises(ResearchInputError):
            load_h1_csv(data(),asof_utc="2026-01-01T04:00:00Z",max_rows=2)

    def test_fail_closed_missing_source_and_bad_cost(self):
        valid={"asof_utc":"2026-01-01T04:00:00Z","broker":"Demo",
               "symbol":"EURUSD","capture_method":"MT5 offline snapshot",
               "roundtrip_cost_price":D("0.25")}
        for kw in ({"broker":""},{"symbol":""},{"capture_method":""},
                   {"roundtrip_cost_price":D("NaN")},
                   {"roundtrip_cost_price":D("-1")},
                   {"roundtrip_cost_price":0.25}):
            with self.subTest(kw=kw),self.assertRaises(ResearchInputError):
                evaluate_csv(data(),**(valid|kw))

    def test_reject_nonbytes(self):
        with self.assertRaises(ResearchInputError):
            load_h1_csv(ROWS,asof_utc="2026-01-01T04:00:00Z")
