import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from artifact_receipt import compare, load_receipt, main, ReceiptRejected

A = "a" * 64
B = "b" * 64
C = "c" * 64
REV = "d" * 64

def fixture(phase):
    return {
        "receipt_schema_version": 1,
        "phase": phase,
        "revision": REV,
        "build_manifest_sha256": A,
        "source_archive_sha256": B,
        "targets": [
            {"target": "Experts/ForexBots.ex5", "sha256": C},
            {"target": "Scripts/FxCoreTests.ex5", "sha256": A},
        ],
    }

class ArtifactReceiptTests(unittest.TestCase):
    def test_matched_is_disk_only(self):
        r = compare(fixture("BEFORE"), fixture("AFTER"))
        self.assertEqual(r, {"disk_continuity": "DISK_CONTINUITY_MATCH",
                             "runtime_identity": "UNVERIFIED",
                             "release_gate": "INCONCLUSIVE"})

    def test_mismatched_fields(self):
        for field, value in (("revision", "e"*64),
                             ("build_manifest_sha256", C),
                             ("source_archive_sha256", C)):
            with self.subTest(field=field):
                after = fixture("AFTER"); after[field] = value
                with self.assertRaises(ReceiptRejected):
                    compare(fixture("BEFORE"), after)

    def test_binary_mismatch(self):
        after = fixture("AFTER"); after["targets"][1]["sha256"] = B
        with self.assertRaises(ReceiptRejected):
            compare(fixture("BEFORE"), after)

    def test_invalid_phases(self):
        for before_phase, after_phase in (("AFTER","BEFORE"),
                                          ("BEFORE","BEFORE"),
                                          ("before","AFTER")):
            with self.subTest(phases=(before_phase,after_phase)):
                with self.assertRaises(ReceiptRejected):
                    compare(fixture(before_phase), fixture(after_phase))

    def test_invalid_hash_and_revision(self):
        for field in ("revision", "build_manifest_sha256", "source_archive_sha256"):
            after = fixture("AFTER"); after[field] = "NOT_A_HASH"
            with self.subTest(field=field), self.assertRaises(ReceiptRejected):
                compare(fixture("BEFORE"), after)
        after = fixture("AFTER"); after["targets"][0]["sha256"] = "f"*63
        with self.assertRaises(ReceiptRejected):
            compare(fixture("BEFORE"), after)

    def test_unknown_fields_and_targets(self):
        for mutation in (
            lambda r: r.update({"private_path": "SECRET"}),
            lambda r: r["targets"].reverse(),
            lambda r: r["targets"].append(r["targets"][0]),
            lambda r: r["targets"][0].update({"file": "SECRET"}),
            lambda r: r["targets"][0].update({"target": "Other.ex5"}),
        ):
            after = fixture("AFTER"); mutation(after)
            with self.assertRaises(ReceiptRejected):
                compare(fixture("BEFORE"), after)

    def test_non_objects(self):
        for value in (None, [], "text", {"receipt_schema_version": 1}):
            with self.subTest(value=value), self.assertRaises(ReceiptRejected):
                compare(fixture("BEFORE"), value)

    def test_duplicate_json_keys_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"receipt.json"
            path.write_text('{"phase":"BEFORE","phase":"AFTER"}', encoding="utf-8")
            with self.assertRaises(ReceiptRejected):
                load_receipt(path)

    def test_file_bound_and_malformed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"receipt.json"
            path.write_bytes(b"x" * (65536+1))
            with self.assertRaises(ReceiptRejected):
                load_receipt(path)
            path.write_bytes(b"\xff\xfe")
            with self.assertRaises(ReceiptRejected):
                load_receipt(path)

    def test_cli_positive_and_privacy(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            b=Path(tmp)/"before.json"; a=Path(tmp)/"after.json"
            b.write_text(json.dumps(fixture("BEFORE")),encoding="utf-8")
            a.write_text(json.dumps(fixture("AFTER")),encoding="utf-8")
            stdout=io.StringIO()
            with contextlib.redirect_stdout(stdout):
                exit_code=main(["--before",str(b),"--after",str(a)])
            self.assertEqual(exit_code,0)
            self.assertEqual(json.loads(stdout.getvalue()),compare(fixture("BEFORE"),fixture("AFTER")))
            self.assertNotIn(REV,stdout.getvalue())
            self.assertNotIn(str(b),stdout.getvalue())

    def test_cli_reused_receipt_rejected(self):
        import contextlib
        import io
        with tempfile.TemporaryDirectory() as tmp:
            b=Path(tmp)/"same.json"
            b.write_text(json.dumps(fixture("BEFORE")),encoding="utf-8")
            err=io.StringIO()
            with contextlib.redirect_stderr(err):
                rc=main(["--before",str(b),"--after",str(b)])
            self.assertEqual(rc,2)
            self.assertNotIn(str(b),err.getvalue())

    def test_sha1_revision_supported(self):
        before=fixture("BEFORE"); after=fixture("AFTER")
        before["revision"]="d"*40
        after["revision"]="d"*40
        self.assertEqual(compare(before,after)["disk_continuity"],"DISK_CONTINUITY_MATCH")
