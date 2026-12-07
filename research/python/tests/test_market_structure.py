import unittest
from decimal import Decimal as D
from market_structure import Bar, confirmed_pivots, classify_structure

def bars(highs, lows=None):
    lows = lows if lows is not None else [1]*len(highs)
    return [Bar(i+1,D(l),D(h),D(l),D(l)) for i,(h,l) in enumerate(zip(highs,lows))]

class PivotTests(unittest.TestCase):
    def test_high(self):
        p=confirmed_pivots(bars([2,3,5,3,2]),2,2)
        self.assertEqual([(x.kind,x.center_time,x.confirmation_time,x.price) for x in p],[("HIGH",3,5,D(5))])
    def test_low(self):
        p=confirmed_pivots(bars([9]*5,[5,4,2,4,5]),2,2)
        self.assertEqual([(x.kind,x.price) for x in p],[("LOW",D(2))])
    def test_ties(self):
        self.assertEqual(confirmed_pivots(bars([2,5,5,3,2]),2,2),())
    def test_outside(self):
        self.assertEqual([x.kind for x in confirmed_pivots(bars([3,6,3],[2,1,2]),1,1)],["HIGH","LOW"])
    def test_insufficient(self):
        self.assertEqual(confirmed_pivots(bars([2,3,5,3]),2,2),())
    def test_asymmetric(self):
        p=confirmed_pivots(bars([2,5,4,3]),1,2)
        self.assertEqual((p[0].center_time,p[0].confirmation_time),(2,4))
    def test_prefix(self):
        data=bars([2,5,3,6,2,7,3],[1,2,1,2,1,2,1])
        full=confirmed_pivots(data,1,1)
        for n in range(len(data)+1):
            self.assertEqual(confirmed_pivots(data[:n],1,1),tuple(x for x in full if x.confirmation_time<=n))
    def test_geometry(self):
        with self.assertRaises(ValueError):
            confirmed_pivots([Bar(1,D(3),D(2),D(1),D(1))],1,1)
    def test_nonfinite(self):
        with self.assertRaises(ValueError):
            confirmed_pivots([Bar(1,D(1),D("NaN"),D(1),D(1))],1,1)
    def test_timestamps(self):
        a,b=bars([2,3])
        for data in ([a,a],[b,a]):
            with self.assertRaises(ValueError):
                confirmed_pivots(data,1,1)
    def test_window(self):
        for left in (0,-1,True,1.5):
            with self.assertRaises(ValueError):
                confirmed_pivots([],left,1)
    def test_price_type(self):
        with self.assertRaises(ValueError):
            confirmed_pivots([Bar(1,1,D(2),D(1),D(1))],1,1)

class ClassificationTests(unittest.TestCase):
    def test_all_labels(self):
        data=bars([3,5,3,6,3,6,3,4,3],[2,1,2,1,2,0.5,2,0.75,2])
        # Exact decimal fixtures: binary fractions here are exactly representable.
        labels=classify_structure(data,1,1)
        self.assertEqual([x.label for x in labels if x.pivot.kind=="HIGH"],
                         ["FIRST_HIGH","HH","EH","LH"])
        self.assertEqual([x.label for x in labels if x.pivot.kind=="LOW"],
                         ["FIRST_LOW","EL","LL","HL"])
    def test_prefix_and_timestamps(self):
        data=bars([2,5,3,6,2,7,3],[1,2,1,2,1,2,1])
        full=classify_structure(data,1,1)
        self.assertEqual(tuple(x.pivot for x in full),confirmed_pivots(data,1,1))
        for n in range(len(data)+1):
            self.assertEqual(classify_structure(data[:n],1,1),
                             tuple(x for x in full if x.pivot.confirmation_time<=n))
    def test_same_kind(self):
        data=bars([2,5,2,4,2])
        self.assertEqual([x.label for x in classify_structure(data,1,1)],
                         ["FIRST_HIGH","LH"])
    def test_dual_pivot(self):
        self.assertEqual([x.label for x in classify_structure(bars([3,6,3],[2,1,2]),1,1)],
                         ["FIRST_HIGH","FIRST_LOW"])
    def test_empty(self):
        self.assertEqual(classify_structure([],1,1),())
    def test_invalid_input(self):
        with self.assertRaises(ValueError):
            classify_structure([Bar(1,D(3),D(2),D(1),D(1))],1,1)
    def test_equal_low_neighbors(self):
        self.assertEqual(confirmed_pivots(bars([9]*5,[5,2,2,4,5]),2,2),())
