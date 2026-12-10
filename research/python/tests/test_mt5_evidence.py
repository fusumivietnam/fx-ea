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

class CrossDayTests(unittest.TestCase):
    def test_unscoped_day(self):
        text = ""
        for hour in range(24):
            stamp = "2026.12.09 %02d:00" % hour
            text += row(OBS.replace("2026.12.07 20:00",stamp))
            text += row(OBS.replace("2026.12.07 20:00",stamp).replace("EURUSD","GBPUSD"))
            text += row(SYNC.replace("2026.12.07 20:00",stamp).replace("symbols=1","symbols=2"))
        r = analyze(text)
        self.assertEqual((r["unscoped_alignment_candidates"],r["complete_alignment_candidates"],r["unscoped_observations"]),(24,0,48))
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")
    def test_cross_file_init(self):
        from mt5_evidence import analyze_snapshots
        r = analyze_snapshots([row(INIT),row(OBS)+row(SYNC)])
        self.assertEqual((r["session_count"],r["complete_alignment_candidates"],r["snapshot_count"]),(1,1,2))
    def test_unscoped_duplicate(self):
        r=analyze(row(OBS)*2+row(SYNC)*2)
        self.assertEqual((r["unscoped_duplicate_candidates"],r["unscoped_repeated_sync_candidates"],r["unscoped_alignment_candidates"]),(1,1,1))
    def test_reset(self):
        r=analyze(row(OBS)+row(INIT)+row(SYNC))
        self.assertEqual(r["complete_alignment_candidates"],0)
    def test_fault_reset(self):
        r=analyze(row(OBS)+row("FXSTATE checkpoint failure; observation stopped")+row(SYNC))
        self.assertEqual(r["unscoped_alignment_candidates"],0)
    def test_source_isolation(self):
        r=analyze(row(OBS)+row(SYNC,"ForexBots (GBPUSD,H1)"))
        self.assertEqual(r["unscoped_alignment_candidates"],0)
    def test_tail_boundary(self):
        from mt5_evidence import analyze_snapshots
        r=analyze_snapshots([row(INIT)+row(OBS).rstrip("\n"),row(SYNC)])
        self.assertEqual((r["truncated_tail_count"],r["complete_alignment_candidates"]),(1,0))
    def test_no_retroactive_match(self):
        r=analyze(row(SYNC)+row(OBS)+row(SYNC))
        self.assertEqual(r["unscoped_alignment_candidates"],0)
    def test_cli_inputs(self):
        from mt5_evidence import read_snapshots
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as folder:
            p=Path(folder)/"one.log"
            p.write_bytes(b"")
            with self.assertRaises(ValueError):
                read_snapshots([p])
            p.write_bytes(row(INIT).encode())
            with self.assertRaises(ValueError):
                read_snapshots([p,p])
            self.assertEqual(read_snapshots([p]),[row(INIT)])
            with self.assertRaises(ValueError):
                read_snapshots([p],limit=1)


class SlowStatisticsTests(unittest.TestCase):
    def test_empty_statistics(self):
        r = analyze("")
        self.assertEqual(r["schema_version"], 7)
        self.assertEqual(r["slow_elapsed_ms"], {"samples":0,"min":None,"max":None,"mean_floor":None,"p95":None})
    def test_scope_and_threshold(self):
        r = analyze(row("FXSLOW elapsed_ms=2000 count=1")+row(INIT)+row("FXSLOW elapsed_ms=4001 count=1"))
        self.assertEqual(r["slow_elapsed_ms"], {"samples":2,"min":2000,"max":4001,"mean_floor":3000,"p95":4001})
        self.assertEqual(r["scoped_slow_elapsed_ms"]["min"],4001)
        self.assertEqual(r["unscoped_slow_elapsed_ms"]["min"],2000)
    def test_nearest_rank(self):
        r=analyze("".join(row("FXSLOW elapsed_ms=%d count=%d"%(2000+i,i+1)) for i in range(20)))
        self.assertEqual(r["slow_elapsed_ms"]["p95"],2018)
    def test_invalid_bounds(self):
        r=analyze("".join(row("FXSLOW elapsed_ms=%s count=%s"%pair) for pair in [(1999,1),(2000,0),(2**64,1),(2000,2**64)]))
        self.assertEqual(r["malformed_event_count"],4)
        self.assertEqual(r["slow_elapsed_ms"]["samples"],0)
    def test_fault_boundary(self):
        r=analyze(row(INIT)+row("FXSLOW elapsed_ms=2000 count=1")+row("FXSTATE checkpoint failure; observation stopped")+row("FXSLOW elapsed_ms=3000 count=2"))
        self.assertEqual(r["scoped_slow_elapsed_ms"]["samples"],1)
        self.assertEqual(r["unscoped_slow_elapsed_ms"]["samples"],1)
    def test_cross_day_statistics(self):
        from mt5_evidence import analyze_snapshots
        r=analyze_snapshots([row(INIT),row("FXSLOW elapsed_ms=2500 count=1")])
        self.assertEqual(r["scoped_slow_elapsed_ms"]["samples"],1)


PERF = "FXPERF entries=2 completed=1 early_exit=1 overruns=1 total_us=3000000 max_us=2000000 market_us=1000000 checkpoint_us=100 sync_us=200 logging_us=300"

class PerformanceWindowTests(unittest.TestCase):
    def test_window(self):
        r=analyze(row(INIT)+row(PERF))
        self.assertEqual(r["performance"]["entries"],2)
        self.assertEqual(r["performance"]["windows"],1)
        self.assertEqual(r["performance"]["max_us"],2000000)
        self.assertEqual(r["performance"]["market_us"],1000000)
        self.assertEqual(r["performance"]["overruns"],1)
        self.assertEqual(r["slow_cycle_count"],0)
    def test_multiple(self):
        r=analyze(row(PERF)*2)
        self.assertEqual(r["performance"]["entries"],4)
        self.assertEqual(r["performance"]["max_us"],2000000)
        self.assertEqual(r["performance"]["total_us"],6000000)
    def test_no_windows(self):
        r=analyze(row(INIT))
        self.assertEqual(r["performance"]["windows"],0)
        self.assertIsNone(r["performance"]["max_us"])
    def test_invalid_windows(self):
        for bad in [PERF.replace("entries=2","entries=61"),PERF.replace("completed=1","completed=2"),
                    PERF.replace("overruns=1","overruns=0"),PERF.replace("market_us=1000000","market_us=3000000"),
                    PERF.replace("max_us=2000000","max_us=4000000"),
                    PERF.replace("total_us=3000000","total_us=18446744073709551616"),
                    PERF.replace("overruns=1","overruns=2"),PERF+" secret=1"]:
            with self.subTest(bad=bad):
                r=analyze(row(bad))
                self.assertEqual(r["malformed_event_count"],1)
                self.assertEqual(r["performance"]["windows"],0)
    def test_foreign_source(self):
        r=analyze(row(PERF,"OtherEA (X,H1)"))
        self.assertEqual(r["performance"]["entries"],0)


class SegmentLatencyTests(unittest.TestCase):
    def test_segment_performance(self):
        r=analyze(row(PERF)+row(INIT)+row(OBS)+row(SYNC)+row(PERF)+row(INIT)+row(PERF))
        self.assertEqual([x["scoped"] for x in r["segments"]],[False,True,True])
        self.assertEqual(sum(x["performance"]["entries"] for x in r["segments"]),r["performance"]["entries"])
        self.assertEqual([x["observation_count"] for x in r["segments"]],[0,1,0])
    def test_fault_boundary(self):
        r=analyze(row(INIT)+row(OBS)+row("FXSTATE checkpoint failure; observation stopped")+row(SYNC)+row(PERF))
        self.assertEqual([x["scoped"] for x in r["segments"]],[True,False])
        self.assertEqual(r["segments"][0]["state_fault_count"],1)
        self.assertEqual(r["segments"][1]["performance"]["windows"],1)
    def test_latency(self):
        r=analyze(row(INIT)+row(OBS)+row(SYNC).replace("02:00:00.001","02:00:02.501"))
        self.assertEqual(r["scoped_sync_latency_ms"]["mean_floor"],2500)
        self.assertEqual(r["segments"][0]["sync_latency_ms"]["samples"],1)
    def test_unscoped_zero(self):
        r=analyze(row(OBS)+row(SYNC))
        self.assertEqual(r["unscoped_sync_latency_ms"]["max"],0)
        self.assertEqual(r["scoped_sync_latency_ms"]["samples"],0)
    def test_invalid_latency(self):
        for text in [row(OBS)*2+row(SYNC),row(OBS)+row(SYNC).replace("02:00:00.001","01:59:59.999"),
                     row(OBS).replace("02:00:00.001","invalid")+row(SYNC)]:
            r=analyze(row(INIT)+text)
            self.assertEqual(r["scoped_sync_latency_ms"]["samples"],0)
            self.assertEqual(r["latency_unavailable_candidates"],1)
            self.assertEqual(r["complete_alignment_candidates"],1)
    def test_cross_file_latency(self):
        from mt5_evidence import analyze_snapshots
        r=analyze_snapshots([row(INIT)+row(OBS),row(SYNC)])
        self.assertEqual(r["complete_alignment_candidates"],1)
        self.assertEqual(r["latency_unavailable_candidates"],1)
    def test_multiple_symbols_clock_regression(self):
        r=analyze(row(INIT)+row(OBS)+row(OBS.replace("EURUSD","GBPUSD")).replace("02:00:00.001","02:00:00.000")+row(SYNC.replace("symbols=1","symbols=2")))
        self.assertEqual(r["latency_unavailable_candidates"],1)
    def test_no_retroactive_latency(self):
        r=analyze(row(INIT)+row(SYNC)+row(OBS)+row(SYNC))
        self.assertEqual(r["scoped_sync_latency_ms"]["samples"],0)
    def test_segment_privacy_and_isolation(self):
        import json
        r=analyze(row(INIT)+row(OBS)+row(SYNC,"ForexBots (PRIVATE,H1)")+row(PERF))
        self.assertEqual(len(r["segments"]),2)
        self.assertEqual(r["segments"][0]["performance"]["windows"],1)
        self.assertNotIn("PRIVATE",json.dumps(r))
        self.assertNotIn("EURUSD",json.dumps(r))
    def test_invalid_event_no_segment(self):
        r=analyze(row(PERF.replace("entries=2","entries=99"))+row("FXOBS invalid"))
        self.assertEqual(r["segments"],[])


GAP_EVENT = "FXGAP symbol=PRIVATE previous=2026.12.07 23:55 latest=2026.12.08 00:10 (session gap or missed observation)"

class GapAlignmentTests(unittest.TestCase):
    def test_gap_midnight(self):
        r=analyze(row(INIT)+row(GAP_EVENT))
        self.assertEqual(r["gap_duration_minutes"],dict(samples=1,min=15,max=15,mean_floor=15,p95=15,total_minutes=15))
        self.assertEqual(r["segments"][0]["gap_duration_minutes"],r["gap_duration_minutes"])
    def test_gap_empty(self):
        r=analyze(row(INIT))
        self.assertEqual(r["gap_duration_minutes"],dict(samples=0,min=None,max=None,mean_floor=None,p95=None,total_minutes=0))
    def test_gap_multiple_segments(self):
        r=analyze(row(GAP_EVENT)+row(INIT)+row(GAP_EVENT.replace("00:10","00:25")))
        self.assertEqual(r["gap_duration_minutes"]["total_minutes"],45)
        self.assertEqual([x["gap_duration_minutes"]["total_minutes"] for x in r["segments"]],[15,30])
    def test_gap_invalid(self):
        r=analyze(row(GAP_EVENT.replace("2026.12.08","2026.12.07"))+row(GAP_EVENT.replace("00:10","99:10")))
        self.assertEqual(r["gap_count"],0)
        self.assertEqual(r["malformed_event_count"],2)
        self.assertEqual(r["segments"],[])
    def test_alignment_outcomes(self):
        text=row(INIT)+row(SYNC)+row(SYNC)
        for minute, expected, observed in [(1,1,1),(2,2,1),(3,1,2)]:
            stamp="20:%02d"%minute
            for symbol in ["EURUSD","GBPUSD"][:observed]:
                text+=row(OBS.replace("20:00",stamp).replace("EURUSD",symbol))
            text+=row(SYNC.replace("20:00",stamp).replace("symbols=1","symbols=%d"%expected))
        r=analyze(text)
        self.assertEqual(r["alignment_outcomes"],dict(repeated=1,matched=1,no_observations=1,fewer_observations=1,excess_observations=1))
        self.assertEqual(r["scoped_alignment_outcomes"],r["alignment_outcomes"])
        self.assertEqual(r["segments"][0]["alignment_outcomes"],r["alignment_outcomes"])
        self.assertEqual(r["incomplete_alignment_count"],3)
    def test_unscoped_legacy(self):
        r=analyze(row(OBS)+row(SYNC)+row(SYNC))
        self.assertEqual(r["unscoped_alignment_outcomes"]["matched"],1)
        self.assertEqual(r["unscoped_alignment_outcomes"]["repeated"],1)
        self.assertEqual(r["incomplete_alignment_count"],2)
    def test_reset_and_isolation(self):
        r=analyze(row(INIT)+row(OBS)+row(INIT)+row(SYNC)+row(SYNC,"ForexBots (OTHER,H1)"))
        self.assertEqual(r["alignment_outcomes"]["no_observations"],2)
        self.assertEqual(r["scoped_alignment_outcomes"]["no_observations"],1)
        self.assertEqual(r["unscoped_alignment_outcomes"]["no_observations"],1)
    def test_invalid_sync(self):
        r=analyze(row(SYNC.replace("symbols=1","symbols=33")))
        self.assertEqual(sum(r["alignment_outcomes"].values()),0)
        self.assertEqual(r["malformed_event_count"],1)
    def test_privacy(self):
        import json
        r=json.dumps(analyze(row(GAP_EVENT)+row(INIT)+row(OBS)+row(SYNC)))
        for value in ["PRIVATE","EURUSD","2026.12.07","2026.12.08"]:
            self.assertNotIn(value,r)
    def test_cross_file_no_retroactive(self):
        from mt5_evidence import analyze_snapshots
        r=analyze_snapshots([row(INIT)+row(SYNC),row(OBS)+row(SYNC)])
        self.assertEqual(r["alignment_outcomes"]["no_observations"],1)
        self.assertEqual(r["alignment_outcomes"]["repeated"],1)
        self.assertEqual(r["alignment_outcomes"]["matched"],0)


NATIVE_NAMES = ("aligned","delayed","invalid","buy geometry","invalid stop","sell geometry",
                "missing identifier","execution disabled","empty state key","invalid state key",
                "perf reset","perf outcomes","perf threshold","perf phase totals",
                "perf window ready","perf window reset")

def native_row(message, source="FxCoreTests (SYNTH,H1)"):
    return row(message, source)

def native_suite(n=16, failed=()):
    return "".join(native_row("FXTEST "+("FAIL" if i in failed else "PASS")+" "+name)
                   for i,name in enumerate(NATIVE_NAMES[:n]))+native_row(
                       "FXTEST SUMMARY checks=%d failures=%d"%(n,len(failed)))

class NativeEvidenceTests(unittest.TestCase):
    def test_both_suites(self):
        r=analyze(native_suite(10)+native_suite())["native_tests"]
        self.assertEqual(r["pass_candidates"],2)
        self.assertEqual([x["suite"] for x in r["runs"]],["CORE_10","EXTENDED_16"])
        self.assertEqual(r["runs"][1]["observed_checks"],16)
    def test_failure(self):
        r=analyze(native_suite(failed=(3,)))["native_tests"]
        self.assertEqual(r["fail_candidates"],1)
        self.assertEqual(r["runs"][0]["observed_failures"],1)
    def test_summary_only(self):
        r=analyze(native_row("FXTEST SUMMARY checks=16 failures=0"))["native_tests"]
        self.assertEqual(r["inconclusive_candidates"],1)
        self.assertEqual(r["pass_candidates"],0)
    def test_missing_summary(self):
        r=analyze(native_suite().split("AA\t0\t02:00:00.001\tFxCoreTests (SYNTH,H1)\tFXTEST SUMMARY")[0])["native_tests"]
        self.assertEqual(r["runs"][0]["status"],"INCONCLUSIVE")
        self.assertIsNone(r["runs"][0]["reported_checks"])
    def test_duplicate_and_order(self):
        for text in [native_suite().replace("PASS delayed","PASS aligned"),
                     native_suite().replace("PASS aligned","PASS delayed").replace("PASS invalid","PASS aligned")]:
            self.assertEqual(analyze(text)["native_tests"]["pass_candidates"],0)
    def test_summary_mismatch(self):
        for text in [native_suite().replace("failures=0","failures=1"),native_suite().replace("checks=16","checks=10")]:
            self.assertEqual(analyze(text)["native_tests"]["inconclusive_candidates"],1)
    def test_malformed_poison(self):
        text=native_row("FXTEST PASS secret-private")+native_suite()
        r=analyze(text)["native_tests"]
        self.assertEqual(r["malformed_event_count"],1)
        self.assertEqual(r["pass_candidates"],0)
    def test_cross_file(self):
        from mt5_evidence import analyze_snapshots
        text=native_suite()
        lines=text.splitlines(keepends=True)
        r=analyze_snapshots(["".join(lines[:8]),"".join(lines[8:])])["native_tests"]
        self.assertEqual(r["inconclusive_candidates"],2)
        self.assertEqual(r["pass_candidates"],0)
    def test_source_isolation(self):
        text=native_suite().replace("FxCoreTests (SYNTH,H1)\tFXTEST SUMMARY","FxCoreTests (OTHER,H1)\tFXTEST SUMMARY")
        self.assertEqual(analyze(text)["native_tests"]["inconclusive_candidates"],2)
    def test_foreign_source(self):
        self.assertEqual(analyze(native_suite().replace("FxCoreTests","OtherScript"))["native_tests"]["runs"],[])
    def test_privacy_and_legacy(self):
        import json
        r=analyze(native_suite()+row(INIT)+row(OBS)+row(SYNC))
        self.assertEqual(r["ignored_line_count"],17)
        self.assertEqual(r["complete_alignment_candidates"],1)
        self.assertNotIn("SYNTH",json.dumps(r))
        self.assertEqual(r["artifact_linkage"],"UNVERIFIED")
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")
    def test_invalid_summary(self):
        for suffix in ["checks=0 failures=0","checks=16 failures=17","checks=16 failures=0 private=1"]:
            r=analyze(native_suite().rsplit("FXTEST SUMMARY",1)[0]+"FXTEST SUMMARY "+suffix+"\n")["native_tests"]
            self.assertEqual(r["malformed_event_count"],1)
            self.assertEqual(r["inconclusive_candidates"],1)
    def test_truncated_summary(self):
        r=analyze(native_suite().rstrip("\n"))
        self.assertEqual(r["truncated_tail_count"],1)
        self.assertEqual(r["native_tests"]["pass_candidates"],0)
