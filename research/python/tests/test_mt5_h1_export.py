"""Synthetic read-only export serialization tests; no terminal connection."""
import unittest
from mt5_h1_export import rates_to_csv
from h1_csv_research import ResearchInputError,load_h1_csv

T=1767225600  # 2026-01-01 00:00:00 UTC

def rate(t, o="1.1",h="1.2",l="1.0",c="1.15"):
    return {"time":t,"open":o,"high":h,"low":l,"close":c}

class MT5H1ExporterTests(unittest.TestCase):
    def test_utc_rates_serialized_and_revalidated(self):
        raw=rates_to_csv([rate(T),rate(T+3600)],asof_utc="2026-01-01T02:00:00Z")
        rows,gaps=load_h1_csv(raw,asof_utc="2026-01-01T02:00:00Z")
        self.assertEqual(len(rows),2)
        self.assertEqual(gaps,0)
        self.assertTrue(raw.startswith(b"time_utc,open,high,low,close\n"))

    def test_forming_or_duplicate_rejected(self):
        for data in ([rate(T+3600)], [rate(T),rate(T)],
                     [rate(T+3600),rate(T)]):
            with self.subTest(data=data),self.assertRaises(ResearchInputError):
                rates_to_csv(data,asof_utc="2026-01-01T01:00:00Z")

    def test_empty_bad_price_and_missing_field(self):
        for data in ([],None,[rate(T,h="NaN")],[{"time":T,"open":1}]):
            with self.subTest(data=data),self.assertRaises(ResearchInputError):
                rates_to_csv(data,asof_utc="2026-01-01T02:00:00Z")

    def test_no_private_info_in_csv(self):
        raw=rates_to_csv([rate(T)],asof_utc="2026-01-01T01:00:00Z")
        for value in (b"account",b"server",b"password",b"broker",b"terminal"):
            self.assertNotIn(value,raw.lower())
