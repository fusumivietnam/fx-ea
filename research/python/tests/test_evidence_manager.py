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
