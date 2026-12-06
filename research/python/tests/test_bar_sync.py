import unittest
from bar_sync import aligned_bar, new_event

class BarSyncTests(unittest.TestCase):
    def test_delayed_symbol(self):
        self.assertIsNone(aligned_bar([7200,3600],[True,True]))
    def test_aligned(self):
        self.assertEqual(aligned_bar([7200,7200],[True,True]),7200)
    def test_stale(self):
        self.assertIsNone(aligned_bar([7200,7200],[True,False]))
    def test_empty(self):
        self.assertIsNone(aligned_bar([],[]))
    def test_invalid_shape(self):
        self.assertIsNone(aligned_bar([7200],[True,True]))
    def test_duplicate_and_regression(self):
        self.assertFalse(new_event(7200,7200))
        self.assertFalse(new_event(7200,3600))
        self.assertTrue(new_event(7200,10800))
