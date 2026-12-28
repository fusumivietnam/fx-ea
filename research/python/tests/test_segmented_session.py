"""Synthetic segmented session marker checks: never full coverage proof (#15)."""
import unittest
from segmented_session import assess_segments
from test_session_coverage import line, START, STOP, INIT, OBS, SYNC

START2=line("11:00:00.000","Terminal","MetaTrader 5 build 6380 started for Windows")
STOP2=line("11:20:00.000","Terminal","stopped with 0")
INIT2=INIT.replace("10:01:00.000","11:01:00.000")
OBS2=OBS.replace("10:02:00.000","11:02:00.000")
SYNC2=SYNC.replace("10:02:00.001","11:02:00.001")
GOOD_JOURNAL=START+STOP+START2+STOP2
GOOD_EXPERTS=INIT+OBS+SYNC+INIT2+OBS2+SYNC2

class SegmentedSessionTests(unittest.TestCase):
    def check(self, experts=GOOD_EXPERTS,journal=GOOD_JOURNAL,
              structure="STRUCTURAL_CANDIDATE",clock="CANDIDATE"):
        return assess_segments(experts,journal,snapshot_structure=structure,
                               clock_pair_status=clock)

    def test_two_intervals_all_markers_aligned_but_not_complete(self):
        self.assertEqual(self.check(),
            {"segmented_coverage":"SEGMENTS_ALIGNED","segmented_reason":"MARKERS_ALIGNED","snapshot_completeness":"UNVERIFIED"})

    def test_only_one_interval_has_ea_markers(self):
        result=self.check(experts=INIT2+OBS2+SYNC2)
        self.assertEqual(result["segmented_coverage"],"SEGMENTS_PARTIAL")

    def test_one_interval_supported(self):
        self.assertEqual(self.check(experts=INIT+OBS+SYNC,journal=START+STOP)
                         ["segmented_coverage"],"SEGMENTS_ALIGNED")

    def test_partial_or_ambiguous_journal_boundaries(self):
        for journal in (START+STOP+STOP2, START+START2+STOP2,
                        START+STOP+START2,
                        START+STOP+START2+START2+STOP2):
            with self.subTest(journal=journal):
                self.assertEqual(self.check(journal=journal)["segmented_coverage"],
                                 "SEGMENTS_PARTIAL")

    def test_outside_and_tied_ea_events(self):
        for experts in (
            INIT.replace("10:01:00.000","09:59:00.000") + GOOD_EXPERTS,
            INIT.replace("10:01:00.000","10:00:00.000") + GOOD_EXPERTS,
            INIT+OBS+SYNC+INIT2.replace("11:01:00.000","10:30:00.000")+INIT2+OBS2+SYNC2,
            INIT+OBS+SYNC+INIT2+OBS2+SYNC2.replace("11:02:00.001","11:20:00.000")):
            with self.subTest(experts=experts):
                self.assertEqual(self.check(experts=experts)["segmented_coverage"],
                                 "SEGMENTS_PARTIAL")

    def test_missing_required_events_in_each_segment(self):
        self.assertEqual(self.check(experts=INIT+OBS+SYNC+INIT2+OBS2)
                         ["segmented_coverage"],"SEGMENTS_PARTIAL")
        self.assertEqual(self.check(experts=line("10:05:00.000","Network","other"))
                         ["segmented_coverage"],"SEGMENTS_PARTIAL")

    def test_no_boundaries_unverified(self):
        self.assertEqual(self.check(journal=line("10:00:00.000","Network","other"))
                         ["segmented_coverage"],"SEGMENTS_UNVERIFIED")

    def test_structural_and_clock_fail_closed(self):
        for attrs in ({"structure":"STRUCTURAL_UNAVAILABLE"},
                      {"clock":"UNAVAILABLE"},{"clock":"VERIFIED"}):
            with self.subTest(attrs=attrs):
                self.assertEqual(self.check(**attrs)["segmented_coverage"],
                                 "SEGMENTS_UNVERIFIED")
        self.assertEqual(self.check(journal=STOP2+START)["segmented_coverage"],
                         "SEGMENTS_UNVERIFIED")

    def test_no_raw_operational_metadata_in_result(self):
        result=self.check()
        self.assertEqual(set(result),{"segmented_coverage","segmented_reason","snapshot_completeness"})
        self.assertNotIn("EURUSD",str(result))
        self.assertNotIn("10:",str(result))

    def test_fixed_reasons_and_precedence(self):
        cases = (
            ({}, "SEGMENTS_ALIGNED", "MARKERS_ALIGNED"),
            ({"journal": line("10:00:00.000","Network","other")},
             "SEGMENTS_UNVERIFIED", "NO_BOUNDARIES"),
            ({"journal": START+START2+STOP2},
             "SEGMENTS_PARTIAL", "OVERLAPPING_START"),
            ({"journal": STOP+START2+STOP2},
             "SEGMENTS_PARTIAL", "ORPHAN_BOUNDARY"),
            ({"journal": START+STOP+START2},
             "SEGMENTS_PARTIAL", "ORPHAN_BOUNDARY"),
            ({"journal": START+STOP+START2+START2+STOP2},
             "SEGMENTS_PARTIAL", "OVERLAPPING_START"),
            ({"experts": GOOD_EXPERTS.replace("10:01:00.000","09:59:00.000")},
             "SEGMENTS_PARTIAL", "EVENT_OUTSIDE_SEGMENTS"),
            ({"experts": INIT+OBS+SYNC+INIT2+OBS2},
             "SEGMENTS_PARTIAL", "MISSING_SEGMENT_EVENTS"),
            ({"structure": "STRUCTURAL_UNAVAILABLE"},
             "SEGMENTS_UNVERIFIED", "INPUT_UNVERIFIED"),
            ({"clock": "UNAVAILABLE"},
             "SEGMENTS_UNVERIFIED", "INPUT_UNVERIFIED"),
            ({"journal": STOP2+START},
             "SEGMENTS_UNVERIFIED", "INPUT_UNVERIFIED"),
        )
        for kwargs, expected_coverage, expected_reason in cases:
            with self.subTest(reason=expected_reason,kwargs=kwargs):
                result=self.check(**kwargs)
                self.assertEqual(result["segmented_coverage"],expected_coverage)
                self.assertEqual(result["segmented_reason"],expected_reason)
                self.assertEqual(result["snapshot_completeness"],"UNVERIFIED")

    def test_boundary_reason_precedes_unassigned_event(self):
        experts=INIT.replace("10:01:00.000","09:59:00.000")+GOOD_EXPERTS
        result=self.check(experts=experts,journal=START+START2+STOP2)
        self.assertEqual(result["segmented_reason"],"OVERLAPPING_START")
        self.assertEqual(result["segmented_coverage"],"SEGMENTS_PARTIAL")

    def test_unassigned_event_precedes_missing_events(self):
        experts=INIT.replace("10:01:00.000","09:59:00.000")+INIT2
        result=self.check(experts=experts)
        self.assertEqual(result["segmented_reason"],"EVENT_OUTSIDE_SEGMENTS")

    def test_equal_boundary_time_unassigned(self):
        experts=GOOD_EXPERTS.replace("10:01:00.000","10:00:00.000")
        self.assertEqual(self.check(experts=experts)["segmented_reason"],
                         "EVENT_OUTSIDE_SEGMENTS")
