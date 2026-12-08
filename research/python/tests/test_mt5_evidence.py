import unittest
from mt5_evidence import analyze, decode_snapshot

def row(message, source="ForexBots (EURUSD,H1)"):
    return "AA\t0\t02:00:00.001\t"+source+"\t"+message+"\n"

INIT="FX-EA observation only; orders disabled"
OBS="FXOBS symbol=EURUSD bar=2026.12.07 20:00 spread_points=4.00"
SYNC="FXSYNC bar=2026.12.07 20:00 symbols=1"

class EvidenceTests(unittest.TestCase):
    def test_alignment(self):
        r=analyze(row(INIT)+row(OBS)+row(SYNC))
        self.assertEqual((r["observation_count"],r["complete_alignment_candidates"]),(1,1))
    def test_duplicate(self):
        self.assertEqual(analyze(row(INIT)+row(OBS)*2)["duplicate_observations"],1)
    def test_restart(self):
        r=analyze((row(INIT)+row(OBS)+row(SYNC))*2)
        self.assertEqual((r["session_count"],r["duplicate_observations"]),(2,0))
    def test_partial(self):
        r=analyze(row(OBS)+row(SYNC))
        self.assertEqual((r["unscoped_observations"],r["complete_alignment_candidates"]),(1,0))
    def test_missing_obs(self):
        self.assertEqual(analyze(row(INIT)+row(SYNC))["incomplete_alignment_count"],1)
    def test_distinct_symbols(self):
        r=analyze(row(INIT)+row(OBS)+row(OBS.replace("EURUSD","GBPUSD"))+row(SYNC.replace("symbols=1","symbols=2")))
        self.assertEqual(r["complete_alignment_candidates"],1)
    def test_privacy(self):
        import json
        r=json.dumps(analyze(row("FXOBS secret=12345")+row("account private-server")+row(OBS)))
        for secret in ("12345","private-server","EURUSD","2026.12.07"):
            self.assertNotIn(secret,r)
    def test_foreign_source(self):
        self.assertEqual(analyze(row(OBS,"OtherEA (EURUSD,H1)"))["observation_count"],0)
    def test_malformed(self):
        self.assertEqual(analyze(row(OBS.replace("20:00","99:00")))["malformed_event_count"],1)
    def test_diagnostics(self):
        r=analyze(row("FXGAP symbol=EURUSD previous=2026.12.07 19:00 latest=2026.12.07 21:00 (session gap or missed observation)")+row("FXSLOW elapsed_ms=2000 count=1")+row("FXSTATE checkpoint failure; observation stopped")+row("FXSTATE exclusive observation lock unavailable"))
        self.assertEqual((r["gap_count"],r["slow_cycle_count"],r["state_fault_count"],r["lock_rejection_count"]),(1,1,1,1))
    def test_utf16(self):
        self.assertEqual(decode_snapshot(row(OBS).encode("utf-16")),row(OBS))
    def test_utf8(self):
        self.assertEqual(decode_snapshot(row(OBS).encode("utf-8-sig")),row(OBS))
    def test_invalid_bytes(self):
        with self.assertRaises(ValueError):
            decode_snapshot(b"\xff")
    def test_bounds(self):
        with self.assertRaises(ValueError):
            decode_snapshot(b"x"*9,limit=8)
    def test_inconclusive(self):
        self.assertEqual(analyze("")["release_gate"],"INCONCLUSIVE")
    def test_other_chart_lock(self):
        r=analyze(row(INIT)+row(OBS)+row("FXSTATE exclusive observation lock unavailable","ForexBots (GBPUSD,H1)")+row(SYNC))
        self.assertEqual(r["complete_alignment_candidates"],1)
    def test_trailing_partial(self):
        self.assertEqual(analyze(row(OBS).rstrip("\n"))["truncated_tail_count"],1)
    def test_repeat_sync(self):
        r=analyze(row(INIT)+row(OBS)+row(SYNC)*2)
        self.assertEqual((r["complete_alignment_candidates"],r["repeated_sync_count"]),(1,1))
