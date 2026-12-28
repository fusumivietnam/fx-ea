"""Synthetic, no Terminal or real EX5 access."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import evidence_manager as em

class EvidenceManagerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.private = root / "receipts"
        self.private.mkdir()
        self.evidence = root / "build"
        self.evidence.mkdir()
        self.terminal = root / "terminal"
        (self.terminal / "MQL5" / "Experts").mkdir(parents=True)
        (self.terminal / "MQL5" / "Scripts").mkdir()
        (self.terminal / "MQL5" / "Experts" / "ForexBots.ex5").write_bytes(b"a")
        (self.terminal / "MQL5" / "Scripts" / "FxCoreTests.ex5").write_bytes(b"b")
        (self.evidence / "build-evidence.json").write_text(json.dumps({"revision": "f"*64}))
        self.paths = {"evidence": self.evidence, "terminal": self.terminal,
                      "private_dir": self.private}

    def test_valid_config_and_build_revision(self):
        config = self.private / "manager-config.json"
        config.write_text(json.dumps({k: str(v) for k,v in self.paths.items()}))
        self.assertEqual(em.load_config(config), self.paths)
        self.assertEqual(em._manifest_revision(self.evidence), "f"*64)

    def test_setup_and_refuse_overwrite(self):
        config=self.private/"manager-config.json"
        prompts=iter(map(str,self.paths.values()))
        em.configure(input_fn=lambda _: next(prompts),config=config)
        self.assertEqual(em.load_config(config), self.paths)
        with self.assertRaises(em.ManagerError):
            em.configure(input_fn=lambda _: "ignored",config=config)

    def test_invalid_config_missing_files(self):
        config=self.private/"manager-config.json"
        config.write_text(json.dumps({**{k: str(v) for k,v in self.paths.items()}, "secret": "bad"}))
        with self.assertRaises(em.ManagerError):
            em.load_config(config)
        config.unlink()
        (self.terminal/"MQL5"/"Scripts"/"FxCoreTests.ex5").unlink()
        with self.assertRaises(em.ManagerError):
            em._private_config({k: str(v) for k,v in self.paths.items()})

    def test_before_requires_closed_terminal(self):
        with patch.object(em,"_terminal_closed",side_effect=em.ManagerError("running")):
            with patch.object(em,"_run") as runner:
                with self.assertRaises(em.ManagerError):
                    em.action("3",self.paths)
                runner.assert_not_called()

    def test_existing_before_cannot_overwrite(self):
        (self.private/"before.json").write_text("{}")
        with patch.object(em,"_terminal_closed"), patch.object(em,"_run") as runner:
            with self.assertRaises(em.ManagerError):
                em.action("3",self.paths)
            runner.assert_not_called()

    def test_after_requires_before(self):
        with patch.object(em,"_terminal_closed"),patch.object(em,"_run") as runner:
            with self.assertRaises(em.ManagerError):
                em.action("4",self.paths,input_fn=lambda _: "YES")
            runner.assert_not_called()

    def test_after_cancelled(self):
        (self.private/"before.json").write_text("{}")
        with patch.object(em,"_terminal_closed"),patch.object(em,"_run") as runner:
            with self.assertRaises(em.ManagerError):
                em.action("4",self.paths,input_fn=lambda _: "no")
            runner.assert_not_called()

    def test_after_runs_existing_verifier_only_when_confirmed(self):
        (self.private/"before.json").write_text("{}")
        def fake_verifier(argv, timeout=120):
            target = self.private / "after.json"
            target.write_text(json.dumps({
                "receipt_schema_version": 1,
                "phase": "AFTER",
                "revision": "f"*64,
                "build_manifest_sha256": "a"*64,
                "source_archive_sha256": "b"*64,
                "targets": [
                    {"target":"Experts/ForexBots.ex5","sha256":"c"*64},
                    {"target":"Scripts/FxCoreTests.ex5","sha256":"d"*64},
                ],
            }))
            return ""
        with patch.object(em,"_terminal_closed"),patch.object(em,"_run",side_effect=fake_verifier) as runner:
            em.action("4",self.paths,input_fn=lambda _: "YES")
            self.assertEqual(runner.call_count,1)
            argv=runner.call_args.args[0]
            self.assertIn("-ReceiptPhase",argv)
            self.assertIn("AFTER",argv)
            self.assertIn("powershell.exe",argv)
            self.assertIn("-File",argv)

    def test_comparator_strict_and_privacy(self):
        (self.private/"before.json").write_text("{}")
        (self.private/"after.json").write_text("{}")
        good=json.dumps({"disk_continuity":"DISK_CONTINUITY_MATCH",
                         "runtime_identity":"UNVERIFIED","release_gate":"INCONCLUSIVE"})
        with patch.object(em,"_run",return_value=good):
            output=io.StringIO()
            with contextlib.redirect_stdout(output):
                em.action("5",self.paths)
            self.assertNotIn(str(self.private),output.getvalue())
            self.assertIn("INCONCLUSIVE",output.getvalue())
        with patch.object(em,"_run",return_value='{"disk_continuity":"PASS"}'):
            with self.assertRaises(em.ManagerError):
                em.action("5",self.paths)

    def test_verifier_failure_never_claims_pass(self):
        with patch.object(em,"_run",side_effect=em.ManagerError("rejected")):
            output=io.StringIO()
            with contextlib.redirect_stdout(output), self.assertRaises(em.ManagerError):
                em.action("2",self.paths)
            self.assertNotIn("VERIFICATION PASS",output.getvalue())

    def test_refuse_private_in_checkout(self):
        with self.assertRaises(em.ManagerError):
            em._outside_repo(em.ROOT/"private.json")

    def test_nonwindows_terminal_probe_rejects(self):
        with patch.object(em.os,"name","posix"):
            with self.assertRaises(em.ManagerError):
                em._terminal_closed()

    def test_success_exit_missing_receipt_must_reject(self):
        with patch.object(em,"_terminal_closed"),patch.object(em,"_run",return_value=""):
            output=io.StringIO()
            with contextlib.redirect_stdout(output), self.assertRaises(em.ManagerError):
                em.action("3",self.paths)
            self.assertNotIn("RECEIPT CREATED",output.getvalue())

    def test_powershell_synthetic_menu_uses_file_not_shell(self):
        with patch.object(em,"_run",return_value="") as runner:
            em.action("8",self.paths)
            argv=runner.call_args.args[0]
            self.assertEqual(argv[:4], ["powershell.exe","-NoProfile","-NonInteractive","-File"])
            self.assertTrue(argv[-1].endswith("test-mql5-artifacts.ps1"))

    def log_pair(self):
        experts = self.private / "experts" / "20261223.log"
        journal = self.private / "journal" / "20261223.log"
        experts.parent.mkdir(exist_ok=True)
        journal.parent.mkdir(exist_ok=True)
        experts.write_text("synthetic")
        journal.write_text("synthetic")
        return experts, journal

    def test_log_pair_valid_no_private_output(self):
        experts, journal = self.log_pair()
        prompts = iter((str(experts), str(journal), "YES"))
        report = json.dumps({"correlation_schema_version":6,"clock_pair_status":"CANDIDATE",
                             "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                             "paired_intervals":1})
        with patch.object(em,"_run",return_value=report) as runner:
            output=io.StringIO()
            with contextlib.redirect_stdout(output):
                em.action("9", self.paths, input_fn=lambda _: next(prompts))
            self.assertIn("NOT COMPLETENESS PROOF",output.getvalue())
            self.assertNotIn(str(self.private),output.getvalue())
            self.assertIn("--same-terminal-clock",runner.call_args.args[0])

    def test_log_pair_requires_matching_dates(self):
        experts, journal = self.log_pair()
        other=journal.with_name("20261222.log")
        journal.rename(other)
        prompts=iter((str(experts),str(other),"YES"))
        with patch.object(em,"_run") as runner, self.assertRaises(em.ManagerError):
            em.action("9",self.paths,input_fn=lambda _: next(prompts))
        runner.assert_not_called()

    def test_log_pair_requires_clock_confirmation(self):
        experts, journal = self.log_pair()
        prompts=iter((str(experts),str(journal),"NO"))
        with patch.object(em,"_run") as runner, self.assertRaises(em.ManagerError):
            em.action("9",self.paths,input_fn=lambda _: next(prompts))
        runner.assert_not_called()

    def test_log_pair_rejects_missing_and_same_file(self):
        experts, journal = self.log_pair()
        for second in (experts, self.private/"missing.log"):
            prompts=iter((str(experts),str(second),"YES"))
            with self.subTest(second=second.name), patch.object(em,"_run") as runner:
                with self.assertRaises(em.ManagerError):
                    em.action("9",self.paths,input_fn=lambda _: next(prompts))
                runner.assert_not_called()

    def test_log_pair_rejects_optimistic_report(self):
        experts, journal=self.log_pair()
        for report in ({"correlation_schema_version":6,"clock_pair_status":"VERIFIED",
                        "artifact_linkage":"VERIFIED","release_gate":"PASS","paired_intervals":1},
                       {"correlation_schema_version":6,"clock_pair_status":"CANDIDATE",
                        "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                        "paired_intervals":True},
                       {"correlation_schema_version":5,"clock_pair_status":"CANDIDATE",
                        "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                        "paired_intervals":0}):
            prompts=iter((str(experts),str(journal),"YES"))
            with self.subTest(report=report),patch.object(em,"_run",return_value=json.dumps(report)):
                with self.assertRaises(em.ManagerError):
                    em.action("9",self.paths,input_fn=lambda _: next(prompts))

    def test_menu9_structural_candidate_without_completeness_claim(self):
        experts, journal = self.log_pair()
        line = "AA\t0\t10:06:29.438\tExperts\tFXTEST PASS aligned\n"
        experts.write_text(line, encoding="utf-8")
        journal.write_text(line, encoding="utf-8")
        report = json.dumps({"correlation_schema_version":6,"clock_pair_status":"CANDIDATE",
                             "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                             "paired_intervals":1})
        prompts = iter((str(experts),str(journal),"YES"))
        out=io.StringIO()
        with patch.object(em,"_run",return_value=report), contextlib.redirect_stdout(out):
            em.action("9",self.paths,input_fn=lambda _:next(prompts))
        self.assertIn("SNAPSHOT_STRUCTURE: STRUCTURAL_CANDIDATE",out.getvalue())
        self.assertIn("SNAPSHOT_COMPLETENESS: UNVERIFIED",out.getvalue())
        self.assertNotIn(str(self.private),out.getvalue())

    def test_menu9_invalid_structural_input_is_not_completeness(self):
        experts, journal = self.log_pair()
        report = json.dumps({"correlation_schema_version":6,"clock_pair_status":"CANDIDATE",
                             "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                             "paired_intervals":1})
        prompts=iter((str(experts),str(journal),"YES"))
        out=io.StringIO()
        with patch.object(em,"_run",return_value=report),contextlib.redirect_stdout(out):
            em.action("9",self.paths,input_fn=lambda _:next(prompts))
        self.assertIn("SNAPSHOT_STRUCTURE: STRUCTURAL_UNAVAILABLE",out.getvalue())
        self.assertIn("SNAPSHOT_COMPLETENESS: UNVERIFIED",out.getvalue())

    def test_menu9_session_coverage_fixed_output(self):
        experts, journal = self.log_pair()
        experts.write_text(
            "AA\t0\t10:01:00.000\tForexBots (EURUSD,M1)\tFX-EA observation only; orders disabled\n"
            "AA\t0\t10:02:00.000\tForexBots (EURUSD,M1)\tFXOBS symbol=EURUSD bar=2026.12.23 10:01 spread_points=12.00\n"
            "AA\t0\t10:02:00.001\tForexBots (EURUSD,M1)\tFXSYNC bar=2026.12.23 10:01 symbols=1\n")
        journal.write_text(
            "AA\t0\t10:00:00.000\tTerminal\tMetaTrader 5 build 6380 started for Windows\n"
            "AA\t0\t10:20:00.000\tTerminal\tstopped with 0\n")
        report=json.dumps({"correlation_schema_version":6,"clock_pair_status":"CANDIDATE",
                           "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                           "paired_intervals":0})
        prompts=iter((str(experts),str(journal),"YES"))
        output=io.StringIO()
        with patch.object(em,"_run",return_value=report),contextlib.redirect_stdout(output):
            em.action("9",self.paths,input_fn=lambda _:next(prompts))
        self.assertIn("SESSION_COVERAGE: COVERAGE_CANDIDATE",output.getvalue())
        self.assertIn("SESSION_REASON: MARKERS_ALIGNED",output.getvalue())
        self.assertIn("SEGMENTED_COVERAGE: SEGMENTS_ALIGNED",output.getvalue())
        self.assertIn("SEGMENTED_REASON: MARKERS_ALIGNED",output.getvalue())
        self.assertIn("SNAPSHOT_COMPLETENESS: UNVERIFIED",output.getvalue())
        self.assertNotIn(str(self.private),output.getvalue())

    def test_menu9_missing_boundaries_never_reports_full_coverage(self):
        experts, journal = self.log_pair()
        report=json.dumps({"correlation_schema_version":6,"clock_pair_status":"CANDIDATE",
                           "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE",
                           "paired_intervals":0})
        prompts=iter((str(experts),str(journal),"YES"))
        output=io.StringIO()
        with patch.object(em,"_run",return_value=report),contextlib.redirect_stdout(output):
            em.action("9",self.paths,input_fn=lambda _:next(prompts))
        self.assertIn("SESSION_COVERAGE: COVERAGE_UNVERIFIED",output.getvalue())
        self.assertIn("SESSION_REASON: INPUT_UNVERIFIED",output.getvalue())
        self.assertIn("SEGMENTED_COVERAGE: SEGMENTS_UNVERIFIED",output.getvalue())
        self.assertIn("SEGMENTED_REASON: INPUT_UNVERIFIED",output.getvalue())
        self.assertIn("SNAPSHOT_COMPLETENESS: UNVERIFIED",output.getvalue())
