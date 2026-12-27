"""Synthetic tests for candidate-only MT5 session markers (#15)."""
import unittest
from session_coverage import assess_session

def line(clock,source,message):
    return f"AA\t0\t{clock}\t{source}\t{message}\n"

START=line("10:00:00.000","Terminal","MetaTrader 5 build 6380 started for Windows")
STOP=line("10:20:00.000","Terminal","stopped with 0")
INIT=line("10:01:00.000","ForexBots (EURUSD,M1)","FX-EA observation only; orders disabled")
OBS=line("10:02:00.000","ForexBots (EURUSD,M1)","FXOBS symbol=EURUSD bar=2026.12.23 10:01 spread_points=12.00")
SYNC=line("10:02:00.001","ForexBots (EURUSD,M1)","FXSYNC bar=2026.12.23 10:01 symbols=1")
VALID_EXPERTS=INIT+OBS+SYNC
VALID_JOURNAL=START+STOP

class SessionCoverageTests(unittest.TestCase):
    def outcome(self, e=VALID_EXPERTS,j=VALID_JOURNAL, structure="STRUCTURAL_CANDIDATE",clock="CANDIDATE"):
        return assess_session(e,j,snapshot_structure=structure,clock_pair_status=clock)

    def test_candidate_never_proves_completeness(self):
        result=self.outcome()
        self.assertEqual(result,{"session_coverage":"COVERAGE_CANDIDATE",
                                 "snapshot_completeness":"UNVERIFIED"})

    def test_missing_both_terminal_boundaries_unverified(self):
        self.assertEqual(self.outcome(j=line("10:00:00.000","Network","connected"))["session_coverage"],
                         "COVERAGE_UNVERIFIED")

    def test_partial_boundaries_incomplete(self):
        for journal in (START,STOP,START+START+STOP,START+STOP+STOP):
            with self.subTest(journal=journal):
                self.assertEqual(self.outcome(j=journal)["session_coverage"],
                                 "COVERAGE_INCOMPLETE")

    def test_regressing_clock_is_unverified(self):
        for journal in (STOP+START, START+STOP+START):
            with self.subTest(journal=journal):
                self.assertEqual(self.outcome(j=journal)["session_coverage"],
                                 "COVERAGE_UNVERIFIED")

    def test_missing_init_or_emissions_incomplete(self):
        for experts in (OBS+SYNC,INIT+OBS,INIT+SYNC,INIT):
            with self.subTest(experts=experts):
                self.assertEqual(self.outcome(e=experts)["session_coverage"],
                                 "COVERAGE_INCOMPLETE")

    def test_events_outside_interval_incomplete(self):
        for experts in (line("09:59:00.000","ForexBots (EURUSD,M1)",
                             "FX-EA observation only; orders disabled")+OBS+SYNC,
                        INIT+line("10:21:00.000","ForexBots (EURUSD,M1)",
                                  "FXOBS symbol=EURUSD bar=2026.12.23 10:20 spread_points=12.00")
                            +line("10:21:00.001","ForexBots (EURUSD,M1)",
                                  "FXSYNC bar=2026.12.23 10:20 symbols=1")):
            with self.subTest(experts=experts):
                self.assertEqual(self.outcome(e=experts)["session_coverage"],
                                 "COVERAGE_INCOMPLETE")

    def test_equal_timestamp_boundary_unavailable_as_candidate(self):
        experts=INIT.replace("10:01:00.000","10:00:00.000")+OBS+SYNC
        self.assertEqual(self.outcome(e=experts)["session_coverage"],"COVERAGE_INCOMPLETE")

    def test_invalid_or_unavailable_fail_closed(self):
        for kwargs in ({"structure":"STRUCTURAL_UNAVAILABLE"},
                       {"clock":"UNAVAILABLE"},
                       {"structure":"verified"},
                       {"clock":"VERIFIED"}):
            with self.subTest(kwargs=kwargs):
                self.assertEqual(self.outcome(**kwargs)["session_coverage"],"COVERAGE_UNVERIFIED")

    def test_unknown_terminal_messages_not_promoted(self):
        journal=line("10:00:00.000","Terminal","terminal started unofficially")+STOP
        self.assertEqual(self.outcome(j=journal)["session_coverage"],"COVERAGE_INCOMPLETE")
