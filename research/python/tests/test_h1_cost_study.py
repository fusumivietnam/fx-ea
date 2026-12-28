"""Synthetic tests: pre-registered cost grid and no-future-leak partition (#16)."""
import unittest
from decimal import Decimal as D
from h1_cost_study import analyze_costs, COST_GRID, StudyInputError
from test_h1_csv_research import data


class H1CostStudyTests(unittest.TestCase):
    def study(self, payload=None):
        return analyze_costs(
            data() if payload is None else payload,
            asof_utc="2026-01-01T04:00:00Z",
            broker="SECRET_BROKER", symbol="EURUSD",
            capture_method="MT5 local private snapshot")

    def test_grid_order_and_net_price_arithmetic(self):
        x=self.study()
        self.assertEqual(COST_GRID,(D("0"),D("0.00005"),D("0.00010"),
                                    D("0.00020"),D("0.00030")))
        self.assertEqual([r["cost_price"] for r in x["scenarios"]],
                         ["0","0.00005","0.00010","0.00020","0.00030"])
        self.assertEqual([r["whole"]["net_total_price"] for r in x["scenarios"]],
                         ["1","0.99995","0.99990","0.99980","0.99970"])
        for row in x["scenarios"]:
            self.assertEqual(row["whole"]["trade_count"],1)
            self.assertIsNone(row["whole"]["profit_factor"])
            self.assertEqual(row["development"]["trade_count"],0)
            self.assertEqual(row["holdout_diagnostic"]["trade_count"],1)

    def test_many_trades_split_in_chronological_trade_order(self):
        rows=(
            "2026-01-01T00:00:00Z,10,10,10,10\n"
            "2026-01-01T01:00:00Z,11,12,11,12\n"
            "2026-01-01T02:00:00Z,13,13,13,13\n"
            "2026-01-01T03:00:00Z,14,15,14,15\n"
            "2026-01-01T04:00:00Z,16,16,16,16\n"
            "2026-01-01T05:00:00Z,17,17,17,17\n"
            "2026-01-01T06:00:00Z,18,18,18,18\n"
            "2026-01-01T07:00:00Z,19,19,19,19\n"
        )
        from h1_cost_study import analyze_costs
        x=analyze_costs(("time_utc,open,high,low,close\n"+rows).encode(),
                         asof_utc="2026-01-01T08:00:00Z",broker="x",symbol="x",
                         capture_method="x")
        # 5 trades, 70% floor = 3 development and 2 diagnostic.
        for row in x["scenarios"]:
            self.assertEqual(row["whole"]["trade_count"],5)
            self.assertEqual(row["development"]["trade_count"],3)
            self.assertEqual(row["holdout_diagnostic"]["trade_count"],2)
            self.assertEqual(
                D(row["whole"]["net_total_price"]),
                D(row["development"]["net_total_price"]) +
                D(row["holdout_diagnostic"]["net_total_price"]))

    def test_preserve_provenance_and_privacy(self):
        x=self.study()
        self.assertEqual(x["data_provenance"],"DECLARED_UNVERIFIED")
        self.assertEqual(x["snapshot_completeness"],"UNVERIFIED")
        self.assertEqual(x["holdout_class"],"NOT_INDEPENDENT_OOS")
        self.assertEqual(x["release_gate"],"INCONCLUSIVE")
        self.assertFalse(x["order_authorized"])
        self.assertNotIn("SECRET_BROKER",str(x))
        self.assertNotIn("EURUSD",str(x))
        self.assertNotIn("2026-01-01",str(x))

    def test_invalid_input_fails_closed(self):
        with self.assertRaises(StudyInputError):
            self.study(b"corrupt")
        with self.assertRaises(StudyInputError):
            analyze_costs(data(),asof_utc="2026-01-01T03:00:00Z",
                          broker="X",symbol="X",capture_method="X")
        with self.assertRaises(StudyInputError):
            analyze_costs(data(),asof_utc="2026-01-01T04:00:00Z",
                          broker="",symbol="X",capture_method="X")
