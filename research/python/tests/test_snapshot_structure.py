"""Synthetic structural checks; never completeness or no-trade proof."""
import codecs
import unittest
from snapshot_structure import assess, assess_pair

def row(clock="10:06:29.438", source="FxCoreTests (EURUSD,M1)", message="FXTEST PASS aligned"):
    return "AA\t0\t" + clock + "\t" + source + "\t" + message + "\n"

class SnapshotStructureTests(unittest.TestCase):
    def test_positive_pair_is_still_unverified(self):
        result = assess_pair(row().encode(), row(source="Scripts").encode())
        self.assertEqual(result, {"snapshot_structure": "STRUCTURAL_CANDIDATE",
                                  "snapshot_completeness": "UNVERIFIED",
                                  "no_trade_proof": "NOT_ESTABLISHED"})

    def test_empty_and_partial(self):
        for raw in (b"", b"AA\t0\t10:06:29.438\tScripts\tloaded", b"AA\t0\t"):
            with self.subTest(raw=raw), self.assertEqual(assess(raw),"STRUCTURAL_UNAVAILABLE"):
                pass

    def test_bad_columns(self):
        for value in ("AA\t0\t10:06:29.438\tScripts\n",
                      "AA\t0\t10:06:29.438\tScripts\tgood\textra\n"):
            with self.subTest(value=value):
                self.assertEqual(assess(value.encode()),"STRUCTURAL_UNAVAILABLE")

    def test_bad_clock_or_order(self):
        for value in (row("25:06:29.438"),row("10:60:29.438"),
                      row("10:06:99.438"),row("10:06:29"),
                      row("11:00:00.000")+row("10:59:59.999")):
            with self.subTest(value=value):
                self.assertEqual(assess(value.encode()),"STRUCTURAL_UNAVAILABLE")

    def test_utf16_supported(self):
        self.assertEqual(assess(codecs.BOM_UTF16_LE+row().encode("utf-16-le")),"STRUCTURAL_CANDIDATE")

    def test_nul_and_encoding(self):
        self.assertEqual(assess(row().encode()+b"\x00"),"STRUCTURAL_UNAVAILABLE")
        self.assertEqual(assess(b"\xff\x00"),"STRUCTURAL_UNAVAILABLE")

    def test_bounded(self):
        self.assertEqual(assess(row().encode(), limit=4),"STRUCTURAL_UNAVAILABLE")
        self.assertEqual(assess_pair(row().encode(),row().encode(),limit=5)["snapshot_structure"],
                         "STRUCTURAL_UNAVAILABLE")

    def test_pair_fails_closed(self):
        r=assess_pair(row().encode(),b"")
        self.assertEqual(r["snapshot_structure"],"STRUCTURAL_UNAVAILABLE")
        self.assertEqual(r["snapshot_completeness"],"UNVERIFIED")
