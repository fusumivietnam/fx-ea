import unittest
from journal_evidence import analyze_journal

def row(source, message, clock="12:00:00.000"):
    return "AA\t0\t"+clock+"\t"+source+"\t"+message+"\n"

LOSS="'12345': connection to SYNTH-Demo lost"
AUTH="'12345': authorized on SYNTH-Demo through Synthetic access (ping: 1.00 ms, build 1234)"
def lost(clock="12:00:00.000"):
    return row("Network", LOSS, clock)
def auth(clock="12:00:05.000"):
    return row("Network", AUTH, clock)

class JournalTests(unittest.TestCase):
    def test_pair(self):
        r=analyze_journal([lost()+auth()])
        self.assertEqual(r["connection_interval_ms"]["max"],5000)
        self.assertEqual(r["paired_candidates"],1)
        self.assertEqual(r["unmatched_loss_count"],0)
    def test_empty(self):
        r=analyze_journal([""])
        self.assertEqual(r["connection_interval_ms"]["samples"],0)
        self.assertIsNone(r["connection_interval_ms"]["max"])
    def test_repeat_loss(self):
        r=analyze_journal([lost()+lost("12:00:01.000")+auth()])
        self.assertEqual(r["paired_candidates"],0)
        self.assertEqual(r["unmatched_loss_count"],2)
    def test_wrong_context(self):
        r=analyze_journal([lost()+auth().replace("12345","54321")+auth()])
        self.assertEqual(r["paired_candidates"],0)
        self.assertEqual(r["unmatched_authorization_count"],2)
    def test_unknown_network(self):
        r=analyze_journal([lost()+row("Network","unknown", "12:00:01.000")+auth()])
        self.assertEqual(r["paired_candidates"],0)
    def test_clock_regression(self):
        r=analyze_journal([lost()+row("Other","event","11:00:00.000")+auth()])
        self.assertEqual(r["paired_candidates"],0)
    def test_invalid_clock(self):
        r=analyze_journal([lost("25:00:00.000")+auth()])
        self.assertEqual(r["invalid_clock_count"],1)
        self.assertEqual(r["paired_candidates"],0)
    def test_cross_file(self):
        r=analyze_journal([lost(),auth()])
        self.assertEqual(r["paired_candidates"],0)
    def test_lifecycle(self):
        r=analyze_journal([lost()+row("Terminal","stopped with 0","12:00:01.000")+row("Terminal","shutdown with 0","12:00:02.000")+row("Terminal","Synthetic MT5 x64 build 1234 started for Synthetic","12:00:03.000")+auth()])
        self.assertEqual(r["terminal_start_count"],1)
        self.assertEqual(r["terminal_stop_count"],1)
        self.assertEqual(r["terminal_shutdown_count"],1)
        self.assertEqual(r["paired_candidates"],0)
    def test_script_lifecycle(self):
        r=analyze_journal([row("Scripts","script FxCoreTests (SYNTH,H1) loaded successfully")+row("Scripts","script FxCoreTests (SYNTH,H1) removed")+row("Scripts","script Other (SYNTH,H1) removed")])
        self.assertEqual(r["native_script_load_count"],1)
        self.assertEqual(r["native_script_remove_count"],1)
    def test_foreign_source_and_tail(self):
        r=analyze_journal([row("Other",LOSS)+auth().rstrip("\n")])
        self.assertEqual(r["connection_loss_count"],0)
        self.assertEqual(r["authorization_count"],0)
        self.assertEqual(r["truncated_tail_count"],1)
    def test_privacy_and_conservation(self):
        import json
        r=analyze_journal([lost()+auth()+lost("12:00:06.000")])
        self.assertEqual(r["connection_loss_count"],r["paired_candidates"]+r["unmatched_loss_count"])
        self.assertEqual(r["authorization_count"],r["paired_candidates"]+r["unmatched_authorization_count"])
        for secret in ("12345","SYNTH","12:00"):
            self.assertNotIn(secret,json.dumps(r))
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")


class PatternDiagnosticsTests(unittest.TestCase):
    def test_fixed_buckets(self):
        messages = ["authentication failed", "connection refused", "synchronized",
                    "access point changed", "ping 123 ms", "account updated", "opaque"]
        r=analyze_journal(["".join(row("Network",m) for m in messages)])
        self.assertEqual(r["journal_schema_version"],2)
        self.assertEqual(r["unknown_network_diagnostics"],
                         dict(authorization=1,connection=1,synchronization=1,
                              access_point=1,latency=1,account=1,other=1))
    def test_precedence(self):
        r=analyze_journal([row("Network","AUTHORIZATION connection ping account")])
        self.assertEqual(r["unknown_network_diagnostics"]["authorization"],1)
        self.assertEqual(r["unknown_network_diagnostics"]["connection"],0)
    def test_boundaries(self):
        r=analyze_journal([row("Network","accounting shopping reconnectivity")])
        self.assertEqual(r["unknown_network_diagnostics"]["other"],1)
    def test_recognized_excluded(self):
        r=analyze_journal([lost()+auth()])
        self.assertEqual(sum(r["unknown_network_diagnostics"].values()),0)
        self.assertEqual(r["network_record_count"],2)
    def test_pair_guard_unchanged(self):
        r=analyze_journal([lost()+row("Network","ping 10 ms","12:00:01.000")+auth()])
        self.assertEqual(r["paired_candidates"],0)
        self.assertEqual(r["unknown_network_diagnostics"]["latency"],1)
    def test_conservation_multiple_files(self):
        r=analyze_journal([lost()+auth(),row("Network","opaque")+row("Network","account updated")])
        self.assertEqual(r["network_record_count"],4)
        self.assertEqual(sum(r["unknown_network_diagnostics"].values()),r["unknown_network_count"])
    def test_script_other(self):
        r=analyze_journal([row("Scripts","script FxCoreTests (PRIVATE,H1) completed")+
                           row("Scripts","script Other (PRIVATE,H1) completed")+
                           row("Scripts","script FxCoreTests (PRIVATE,H1) removed")])
        self.assertEqual(r["native_script_other_count"],1)
        self.assertEqual(r["native_script_remove_count"],1)
        self.assertEqual(r["ignored_line_count"],2)
    def test_privacy(self):
        import json
        r=analyze_journal([row("Network","account SECRET-987654 ip 192.0.2.1")+
                           row("Scripts","script FxCoreTests (PRIVATE,H1) unknown-secret")])
        for secret in ("SECRET","987654","192.0.2.1","PRIVATE","unknown-secret"):
            self.assertNotIn(secret,json.dumps(r))
    def test_foreign_and_truncated(self):
        r=analyze_journal([row("Other","connection lost")+row("Network","ping").rstrip("\n")])
        self.assertEqual(r["network_record_count"],0)
        self.assertEqual(sum(r["unknown_network_diagnostics"].values()),0)
    def test_empty(self):
        r=analyze_journal([""])
        self.assertEqual(len(r["unknown_network_diagnostics"]),7)
        self.assertEqual(sum(r["unknown_network_diagnostics"].values()),0)


class VerifiedGrammarParityTests(unittest.TestCase):
    def test_script_removed_result_code_count(self):
        from journal_evidence import script_action
        m = "script FxCoreTests (SYNTH,H1) removed (result code 0)"
        self.assertEqual(script_action(m), "removed")
        r=analyze_journal([row("Scripts",m)])
        self.assertEqual(r["native_script_remove_count"],1)
        self.assertEqual(r["native_script_other_count"],0)
        self.assertEqual(r["release_gate"],"INCONCLUSIVE")

    def test_script_nonzero_and_limits(self):
        from journal_evidence import script_action
        prefix = "script FxCoreTests (SYNTH,H1) "
        for code in ("-1","2147483647","-2147483648"):
            with self.subTest(code=code):
                self.assertEqual(script_action(prefix+"removed (result code "+code+")"),"removed")
        for suffix in ("removed (result code 2147483648)",
                       "removed (result code -2147483649)",
                       "removed (result code 0) extra",
                       "loaded successfully (result code 0)"):
            with self.subTest(suffix=suffix):
                self.assertIsNone(script_action(prefix+suffix))

    def test_environment_and_data_path_parity(self):
        from journal_evidence import terminal_type
        env="Windows 11 build 24567, 8 x Synthetic CPU, AVX2, 8 / 16 Gb memory, 30 / 200 Gb disk, GMT+7"
        path=r"C:\Synthetic\MetaQuotes\Terminal\AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
        self.assertEqual(terminal_type(env),"terminal_environment")
        self.assertEqual(terminal_type(path),"terminal_data_path")
        r=analyze_journal([row("Terminal",env)+row("Terminal",path)])
        self.assertEqual(r["journal_schema_version"],2)
        self.assertEqual(r["terminal_start_count"],0)

    def test_terminal_nearmiss_stays_unknown(self):
        from journal_evidence import terminal_type
        self.assertEqual(terminal_type("Windows 11 build 24567 updated"),"terminal_other")
        self.assertEqual(terminal_type(r"C:\Synthetic\MetaQuotes\Terminal\SHORT"),"terminal_other")
