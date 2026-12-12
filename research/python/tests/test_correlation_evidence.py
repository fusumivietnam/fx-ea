import unittest
from correlation_evidence import correlate, validate_paths
from pathlib import Path

def row(source, message, clock):
    return "AA\t0\t"+clock+"\t"+source+"\t"+message+"\n"

LOSS = "'12345': connection to SYNTH-Demo lost"
AUTH = "'12345': authorized on SYNTH-Demo through Synthetic access (ping: 1.00 ms, build 1234)"
GAP = "FXGAP symbol=SYNTH previous=2026.12.07 19:00 latest=2026.12.07 21:00 (session gap or missed observation)"
SLOW = "FXSLOW elapsed_ms=2000 count=1"
def journal():
    return row("Network",LOSS,"12:00:00.000")+row("Network",AUTH,"12:00:05.000")
def expert(msg, clock):
    return row("ForexBots (SYNTH,H1)",msg,clock)

class CorrelationTests(unittest.TestCase):
    def test_inside(self):
        r=correlate(expert(GAP,"12:00:02.000"),journal())
        self.assertEqual(r["gap"]["inside"],1)
    def test_after_boundary(self):
        r=correlate(expert(SLOW,"12:00:15.000")+expert(SLOW,"12:00:15.001"),journal())
        self.assertEqual(r["slow"]["after"],1)
        self.assertEqual(r["slow"]["no_candidate"],1)
    def test_closed_interval(self):
        r=correlate(expert(GAP,"12:00:00.000")+expert(GAP,"12:00:05.000"),journal())
        self.assertEqual(r["gap"]["inside"],2)
    def test_no_pair(self):
        r=correlate(expert(GAP,"12:00:02.000"),row("Network",LOSS,"12:00:00.000"))
        self.assertEqual(r["gap"]["no_candidate"],1)
    def test_unknown_boundary(self):
        j=row("Network",LOSS,"12:00:00.000")+row("Network","unknown","12:00:01.000")+row("Network",AUTH,"12:00:05.000")
        self.assertEqual(correlate(expert(GAP,"12:00:02.000"),j)["gap"]["no_candidate"],1)
    def test_clock_regression(self):
        r=correlate(expert(GAP,"12:00:02.000")+expert(SLOW,"11:00:00.000"),journal())
        self.assertEqual(r["gap"]["unavailable"],1)
        self.assertEqual(r["slow"]["unavailable"],1)
    def test_invalid_clock(self):
        self.assertEqual(correlate(expert(GAP,"25:00:00.000"),journal())["gap"]["unavailable"],1)
    def test_truncated(self):
        self.assertEqual(correlate(expert(GAP,"12:00:02.000"),journal().rstrip("\n"))["gap"]["unavailable"],1)
    def test_bad_envelope(self):
        self.assertEqual(correlate(expert(GAP,"12:00:02.000"),journal()+"bad\n")["gap"]["unavailable"],1)
    def test_invalid_events(self):
        r=correlate(expert(GAP.replace("21:00","18:00"),"12:00:02.000")+expert(SLOW.replace("2000","1999"),"12:00:03.000"),journal())
        self.assertEqual(sum(r["gap"].values()),0)
        self.assertEqual(sum(r["slow"].values()),0)
    def test_paths(self):
        for a,b in [("a/20261210.log","b/20261209.log"),("a/20260230.log","b/20260230.log"),("a/20261210.log","a/20261210.log")]:
            with self.assertRaises(ValueError):
                validate_paths(Path(a),Path(b))
        validate_paths(Path("a/20261210.log"),Path("b/20261210.log"))
    def test_privacy(self):
        import json
        r=correlate(expert(GAP,"12:00:02.000"),journal())
        for secret in ("SYNTH","12345","12:00","2026.12"):
            self.assertNotIn(secret,json.dumps(r))
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")
        self.assertEqual(r["artifact_linkage"],"UNVERIFIED")
