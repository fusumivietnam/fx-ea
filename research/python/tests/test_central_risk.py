import unittest
from dataclasses import replace
from decimal import Decimal as D
from central_risk import Limits, Snapshot, evaluate

class RiskTests(unittest.TestCase):
    def setUp(self):
        self.limits=Limits(D(".01"),D(".04"),D(".10"),D(".02"),D(".05"))
        self.snapshot=Snapshot(D("10000"),D("10000"),D("10000"),D("10000"),
                               D("200"),D("50"),D("0"),True,False)
    def run_case(self, snapshot=None, candidate=D("100"), limits=None):
        return evaluate(snapshot or self.snapshot, limits or self.limits, candidate)
    def test_valid(self):
        r=self.run_case()
        self.assertTrue(r.within_budget)
        self.assertFalse(r.order_authorized)
    def test_trade_limit(self):
        self.assertEqual(self.run_case(candidate=D("101")).reason,"trade_limit")
    def test_portfolio_limit(self):
        s=replace(self.snapshot,open_loss=D("300"))
        self.assertEqual(self.run_case(s).reason,"portfolio_limit")
    def test_exact_portfolio_limit(self):
        s=replace(self.snapshot,open_loss=D("250"))
        self.assertTrue(self.run_case(s).within_budget)
    def test_reservation(self):
        s=replace(self.snapshot,inflight_loss=D("51"))
        self.assertEqual(self.run_case(s).reason,"portfolio_limit")
    def test_incomplete_inventory(self):
        self.assertFalse(self.run_case(replace(self.snapshot,complete=False)).within_budget)
    def test_invalid_equity(self):
        self.assertTrue(self.run_case(replace(self.snapshot,equity=D("0"))).locked)
    def test_nonfinite(self):
        for value in [D("NaN"),D("Infinity"),D("-1")]:
            with self.subTest(value=value):
                self.assertFalse(self.run_case(candidate=value).within_budget)
    def test_missing_baseline(self):
        self.assertTrue(self.run_case(replace(self.snapshot,peak=D("0"))).locked)
    def test_peak_equality(self):
        s=replace(self.snapshot,equity=D("9000"),daily_base=D("9000"),weekly_base=D("9000"))
        self.assertEqual(self.run_case(s).reason,"peak_drawdown")
        self.assertTrue(self.run_case(s).locked)
    def test_daily_equality(self):
        self.assertEqual(self.run_case(replace(self.snapshot,equity=D("9800"))).reason,"daily_loss")
    def test_weekly_equality(self):
        s=replace(self.snapshot,equity=D("9500"),daily_base=D("9500"))
        self.assertEqual(self.run_case(s).reason,"weekly_loss")
    def test_latch_recovery(self):
        self.assertTrue(self.run_case(replace(self.snapshot,locked=True)).locked)
        self.assertFalse(self.run_case(replace(self.snapshot,locked=True)).within_budget)
    def test_invalid_policy(self):
        self.assertFalse(self.run_case(limits=replace(self.limits,trade=D("1.1"))).within_budget)
    def test_peak_below_equity(self):
        self.assertTrue(self.run_case(replace(self.snapshot,peak=D("9999"))).locked)
    def test_invalid_flags(self):
        self.assertFalse(self.run_case(replace(self.snapshot,complete=1)).within_budget)
    def test_no_zero_candidate(self):
        self.assertFalse(self.run_case(candidate=D("0")).within_budget)
    def test_negative_reservation(self):
        self.assertFalse(self.run_case(replace(self.snapshot,inflight_loss=D("-1"))).within_budget)
    def test_wrong_numeric_type(self):
        self.assertFalse(self.run_case(candidate=100.0).within_budget)
