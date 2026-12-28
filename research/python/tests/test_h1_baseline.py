"""Synthetic-only acceptance tests for H1 research baseline (#16)."""
import unittest
from dataclasses import replace
from decimal import Decimal as D
from h1_baseline import Bar, simulate, BaselineInputError


def bar(hour, o, c, high=None, low=None):
    op, cl = D(str(o)), D(str(c))
    hi = D(str(high)) if high is not None else max(op, cl)
    lo = D(str(low)) if low is not None else min(op, cl)
    return Bar(hour * 3600, op, hi, lo, cl)


class H1BaselineTests(unittest.TestCase):
    def test_signal_uses_only_previous_two_closed_closes(self):
        bars = (bar(0, 10, 10),bar(1, 10, 12),bar(2, 13, 13),
                bar(3, 12, 11),bar(4, 15, 15))
        result = simulate(bars, D("0.25"))
        self.assertEqual([t.direction for t in result.trades],[1,-1])
        # i=2 long: 12-13=-1; i=3 short: -(15-12)=-3
        self.assertEqual([t.net for t in result.trades],[D("-1.25"),D("-3.25")])
        self.assertEqual(result.gross_total,D("-4"))
        self.assertEqual(result.net_total,D("-4.50"))
        self.assertEqual(result.expectancy,D("-2.25"))
        self.assertEqual(result.profit_factor,D("0"))
        self.assertEqual((result.wins,result.losses,result.flats),(0,2,0))

    def test_no_future_leak_in_direction(self):
        bars = (bar(0,10,10),bar(1,11,12),bar(2,13,14),bar(3,12,12))
        altered = list(bars)
        altered[2] = bar(2,13,1, high=15, low=1)
        altered[3] = bar(3,12,999,high=999,low=12)
        a=simulate(bars,D("0")); b=simulate(tuple(altered),D("0"))
        self.assertEqual(a.trades[0].direction,b.trades[0].direction)
        self.assertEqual(a.trades[0].net,b.trades[0].net)

    def test_flat_signal_is_not_a_trade(self):
        bars = (bar(0,10,10),bar(1,11,10),bar(2,12,13),bar(3,14,14))
        r=simulate(bars,D("0.1"))
        self.assertEqual(r.trade_count,0)
        self.assertEqual(r.trades,())
        self.assertIsNone(r.profit_factor)
        self.assertIsNone(r.expectancy)

    def test_positive_net_and_zero_losses_has_undefined_profit_factor(self):
        bars=(bar(0,10,10),bar(1,11,12),bar(2,13,13),bar(3,14,15))
        r=simulate(bars,D("0.25"))
        self.assertEqual(r.net_total,D("0.75"))
        self.assertEqual(r.wins,1)
        self.assertIsNone(r.profit_factor)
        self.assertFalse(r.order_authorized)

    def test_roundtrip_cost_can_make_profitable_move_a_loss(self):
        bars=(bar(0,10,10),bar(1,11,12),bar(2,13,13),bar(3,14,15))
        a=simulate(bars,D("0.5")); b=simulate(bars,D("1.5"))
        self.assertEqual(a.net_total,D("0.5"))
        self.assertEqual(b.net_total,D("-0.5"))

    def test_gap_hour_multiples_supported_but_not_intrabar(self):
        bars=(bar(0,10,10),bar(1,11,12),bar(4,13,13),bar(6,14,14))
        self.assertEqual(simulate(bars,D("0")).trade_count,1)

    def test_insufficient_history(self):
        for bars in ((),(bar(0,1,1),),(bar(0,1,1),bar(1,1,2)),
                     (bar(0,1,1),bar(1,1,2),bar(2,2,3))):
            with self.subTest(length=len(bars)):
                self.assertEqual(simulate(bars,D("0")).trade_count,0)

    def test_reject_bad_times_and_ohlc(self):
        good=(bar(0,10,10),bar(1,11,12),bar(2,13,13),bar(3,14,15))
        cases=(
            good[:2]+(replace(good[2],time=good[1].time),)+good[3:],
            good[:2]+(replace(good[2],time=good[1].time+10),)+good[3:],
            good[:2]+(replace(good[2],high=D("1")),)+good[3:],
            good[:2]+(replace(good[2],low=D("99")),)+good[3:],
            good[:2]+(replace(good[2],open=D("NaN")),)+good[3:],
            good[:2]+(replace(good[2],open=13.0),)+good[3:],
        )
        for candidate in cases:
            with self.subTest(candidate=candidate):
                with self.assertRaises(BaselineInputError):
                    simulate(candidate,D("0"))

    def test_reject_bad_cost_and_type(self):
        bars=(bar(0,10,10),bar(1,11,12),bar(2,13,13),bar(3,14,15))
        for value in (D("-0.01"),D("NaN"),D("Infinity"),0.0,"0.1"):
            with self.subTest(value=value),self.assertRaises(BaselineInputError):
                simulate(bars,value)

    def test_no_mutation_and_determinism(self):
        bars=(bar(0,10,10),bar(1,11,12),bar(2,13,13),bar(3,14,15))
        self.assertEqual(simulate(bars,D("0.2")),simulate(bars,D("0.2")))
