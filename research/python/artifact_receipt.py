"""Read-only, private disk-continuity comparison; never loaded EX5 proof."""
import argparse
import json
from pathlib import Path
import re
import sys

LIMIT = 65536
ROOT_KEYS = frozenset(("receipt_schema_version", "phase", "revision",
                       "build_manifest_sha256", "source_archive_sha256", "targets"))
TARGET_KEYS = frozenset(("target", "sha256"))
TARGETS = ("Experts/ForexBots.ex5", "Scripts/FxCoreTests.ex5")
SHA = re.compile(r"[0-9a-f]{64}")
REVISION = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")

class ReceiptRejected(ValueError):
    """Invalid or untrusted receipt. Caller must not print raw input."""

def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ReceiptRejected("duplicate field")
        result[key] = value
    return result

def validate(data, phase):
    if not isinstance(data, dict) or set(data) != ROOT_KEYS:
        raise ReceiptRejected("invalid envelope")
    if type(data["receipt_schema_version"]) is not int or data["receipt_schema_version"] != 1:
        raise ReceiptRejected("invalid schema")
    if data["phase"] != phase:
        raise ReceiptRejected("invalid phase")
    if not isinstance(data["revision"], str) or not REVISION.fullmatch(data["revision"]):
        raise ReceiptRejected("invalid revision")
    for field in ("build_manifest_sha256", "source_archive_sha256"):
        if not isinstance(data[field], str) or not SHA.fullmatch(data[field]):
            raise ReceiptRejected("invalid digest")
    rows = data["targets"]
    if not isinstance(rows, list) or len(rows) != 2:
        raise ReceiptRejected("invalid targets")
    for index, target in enumerate(TARGETS):
        row = rows[index]
        if (not isinstance(row, dict) or set(row) != TARGET_KEYS
                or row["target"] != target
                or not isinstance(row["sha256"], str)
                or not SHA.fullmatch(row["sha256"])):
            raise ReceiptRejected("invalid target")
    return data

def compare(before, after):
    validate(before, "BEFORE")
    validate(after, "AFTER")
    for key in ("revision", "build_manifest_sha256", "source_archive_sha256", "targets"):
        if before[key] != after[key]:
            raise ReceiptRejected("continuity mismatch")
    return {"disk_continuity": "DISK_CONTINUITY_MATCH",
            "runtime_identity": "UNVERIFIED", "release_gate": "INCONCLUSIVE"}

def load_receipt(path: Path):
    if not path.is_file():
        raise ReceiptRejected("invalid file")
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    if not raw or len(raw) > LIMIT:
        raise ReceiptRejected("invalid length")
    try:
        value = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_pairs)
    except (UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        raise ReceiptRejected("invalid document") from exc
    return value

def main(argv=None):
    parser = argparse.ArgumentParser(description="Compare two private EX5 disk verification receipts")
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.before.resolve() == args.after.resolve():
            raise ReceiptRejected("same receipt")
        result = compare(load_receipt(args.before), load_receipt(args.after))
    except (OSError, ReceiptRejected, ValueError):
        print("Private artifact receipt comparison rejected; inspect inputs locally.",
              file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
