"""Safe local operator menu for existing EX5 verification tools (#14)."""
import json
import os
from pathlib import Path
import subprocess
import sys
from artifact_receipt import load_receipt, validate, ReceiptRejected

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "tools" / "verify-mql5-artifacts.ps1"
COMPARATOR = ROOT / "research" / "python" / "artifact_receipt.py"
CONFIG = Path.home() / "FX-EA-Private-Receipts" / "manager-config.json"
BEFORE = "before.json"
AFTER = "after.json"

class ManagerError(ValueError):
    pass

def _outside_repo(path):
    p = path.resolve()
    if p == ROOT or ROOT in p.parents:
        raise ManagerError("Private files must stay outside the public checkout.")
    return p

def _private_config(data):
    if not isinstance(data, dict) or set(data) != {"evidence", "terminal", "private_dir"}:
        raise ManagerError("Invalid private configuration.")
    paths = {}
    for key, value in data.items():
        if not isinstance(value, str) or not value.strip():
            raise ManagerError("Invalid configured directory.")
        p = Path(value).expanduser().resolve()
        if not p.is_dir():
            raise ManagerError("Configured directory is missing.")
        paths[key] = p
    _outside_repo(paths["private_dir"])
    if not (paths["evidence"] / "build-evidence.json").is_file():
        raise ManagerError("Build evidence manifest missing.")
    if not (paths["terminal"] / "MQL5" / "Experts" / "ForexBots.ex5").is_file():
        raise ManagerError("Installed EA missing.")
    if not (paths["terminal"] / "MQL5" / "Scripts" / "FxCoreTests.ex5").is_file():
        raise ManagerError("Installed script missing.")
    return paths

def load_config(config=CONFIG):
    try:
        if config.is_symlink():
            raise ManagerError("Private configuration must not be a symlink.")
        if config.stat().st_size > 8192:
            raise ManagerError("Configuration too large.")
        data = json.loads(config.read_text(encoding="utf-8-sig"))
    except (OSError, UnicodeError, ValueError) as exc:
        raise ManagerError("Configuration unavailable or invalid.") from exc
    return _private_config(data)

def configure(input_fn=input, config=CONFIG):
    if config.exists() or config.is_symlink():
        raise ManagerError("Configuration already exists. Refusing overwrite.")
    print("Configure private evidence paths once (no secrets or account data).")
    data = {
        "evidence": input_fn("Build evidence directory: ").strip(),
        "terminal": input_fn("Demo Terminal Data Folder: ").strip(),
        "private_dir": input_fn("Private receipt directory: ").strip(),
    }
    paths = _private_config(data)
    _outside_repo(config.parent)
    if config.parent.resolve() != paths["private_dir"]:
        raise ManagerError("Receipt directory must match private configuration directory.")
    config.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive create to avoid overwriting prior private settings.
    with config.open("x", encoding="utf-8") as stream:
        json.dump({k: str(v) for k, v in paths.items()}, stream, indent=2)
    print("CONFIGURED. Existing private receipts are unchanged.")

def _manifest_revision(evidence):
    path = evidence / "build-evidence.json"
    if path.stat().st_size > 65536:
        raise ManagerError("Build manifest too large.")
    try:
        record = json.loads(path.read_text(encoding="utf-8-sig"))
        revision = record["revision"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ManagerError("Build manifest invalid.") from exc
    import re
    if not isinstance(revision, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", revision):
        raise ManagerError("Invalid build revision.")
    return revision

def _run(argv, timeout=120):
    try:
        p = subprocess.run(argv, shell=False, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ManagerError("Local tool could not complete.") from exc
    if p.returncode:
        raise ManagerError("Local verification rejected; inspect details privately.")
    return p.stdout

def _terminal_closed():
    if os.name != "nt":
        raise ManagerError("Terminal process gate requires Windows.")
    # Fixed trusted command, never constructed from private user-controlled input.
    probe = ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command",
             "if (Get-Process -Name terminal64 -ErrorAction SilentlyContinue) { exit 3 } else { exit 0 }"]
    try:
        result = subprocess.run(probe, capture_output=True, timeout=15, shell=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ManagerError("Cannot establish Terminal process state.") from exc
    if result.returncode == 3:
        raise ManagerError("MT5 terminal64 is running. Close it first.")
    if result.returncode != 0:
        raise ManagerError("Terminal process state is uncertain.")

def _verification(paths, phase=None):
    if not SCRIPT.is_file():
        raise ManagerError("Existing verifier missing.")
    argv = ["powershell.exe", "-NoProfile", "-NonInteractive", "-File", str(SCRIPT),
            "-EvidenceDirectory", str(paths["evidence"]),
            "-TerminalDataDirectory", str(paths["terminal"]),
            "-ExpectedCommit", _manifest_revision(paths["evidence"])]
    if phase is not None:
        target = _outside_repo(paths["private_dir"] / (BEFORE if phase == "BEFORE" else AFTER))
        if target.exists() or target.is_symlink():
            raise ManagerError("Receipt already exists; will not overwrite.")
        argv.extend(["-ReceiptPhase", phase, "-PrivateReceiptPath", str(target)])
    _run(argv, timeout=180)
    if phase is not None:
        # Do not claim capture merely because PowerShell returned success.
        try:
            validate(load_receipt(target), phase)
        except (OSError, ReceiptRejected, ValueError) as exc:
            raise ManagerError("Private receipt missing or invalid after verification.") from exc
    print("ARTIFACT DISK VERIFICATION PASS: 2/2")
    if phase:
        print(phase + " RECEIPT CREATED (PRIVATE).")
    print("RUNTIME IDENTITY UNVERIFIED; RELEASE INCONCLUSIVE.")

def review_log_pair(input_fn=input):
    """Read-only, explicit same-day snapshots; never order/runtime proof."""
    from correlation_evidence import validate_paths
    experts = Path(input_fn("Private Experts snapshot: ").strip()).expanduser().resolve()
    journal = Path(input_fn("Private Journal snapshot: ").strip()).expanduser().resolve()
    if (not experts.is_file() or not journal.is_file()
            or experts == journal):
        raise ManagerError("Private log snapshots missing or invalid.")
    _outside_repo(experts)
    _outside_repo(journal)
    try:
        validate_paths(experts, journal)
    except (ValueError, OSError) as exc:
        raise ManagerError("Invalid same-day private snapshot pair.") from exc
    if input_fn("Same Terminal and comparable local clocks? Type YES: ").strip() != "YES":
        raise ManagerError("Paired-log review cancelled; clock assertion missing.")
    out = _run([sys.executable, str(ROOT / "research" / "python" / "correlation_evidence.py"),
                "--experts", str(experts), "--journal", str(journal),
                "--same-terminal-clock"], timeout=180)
    try:
        data = json.loads(out)
    except (ValueError, TypeError) as exc:
        raise ManagerError("Paired-log report invalid.") from exc
    if (not isinstance(data, dict) or type(data.get("correlation_schema_version")) is not int
            or data["correlation_schema_version"] != 6
            or data.get("clock_pair_status") not in ("CANDIDATE", "UNAVAILABLE")
            or data.get("artifact_linkage") != "UNVERIFIED"
            or data.get("release_gate") != "INCONCLUSIVE"
            or type(data.get("paired_intervals")) is not int
            or data["paired_intervals"] < 0):
        raise ManagerError("Paired-log report failed conservative schema checks.")
    from snapshot_structure import assess_pair
    from mt5_evidence import LIMIT
    try:
        with experts.open("rb") as stream:
            eraw = stream.read(LIMIT + 1)
        with journal.open("rb") as stream:
            jraw = stream.read(LIMIT + 1)
    except OSError as exc:
        raise ManagerError("Private snapshot structure unavailable.") from exc
    structure = assess_pair(eraw, jraw)
    from session_coverage import assess_session
    from mt5_evidence import decode_snapshot
    coverage = {"session_coverage": "COVERAGE_UNVERIFIED",
                "session_coverage_reason": "INPUT_UNVERIFIED"}
    if structure["snapshot_structure"] == "STRUCTURAL_CANDIDATE":
        try:
            coverage = assess_session(decode_snapshot(eraw), decode_snapshot(jraw),
                                      snapshot_structure=structure["snapshot_structure"],
                                      clock_pair_status=data["clock_pair_status"])
        except (ValueError, UnicodeError, TypeError):
            pass
    print("LOG_PAIR_REVIEW_ACCEPTED (NOT COMPLETENESS PROOF).")
    print("SNAPSHOT_STRUCTURE:", structure["snapshot_structure"])
    print("SNAPSHOT_COMPLETENESS: UNVERIFIED")
    print("SESSION_COVERAGE:", coverage["session_coverage"])
    print("SESSION_REASON:", coverage["session_coverage_reason"])
    from segmented_session import assess_segments
    segments = {"segmented_coverage": "SEGMENTS_UNVERIFIED",
                "segmented_reason": "INPUT_UNVERIFIED"}
    if structure["snapshot_structure"] == "STRUCTURAL_CANDIDATE":
        try:
            segments = assess_segments(decode_snapshot(eraw), decode_snapshot(jraw),
                                       snapshot_structure=structure["snapshot_structure"],
                                       clock_pair_status=data["clock_pair_status"])
        except (ValueError, UnicodeError, TypeError):
            pass
    print("SEGMENTED_COVERAGE:", segments["segmented_coverage"])
    print("SEGMENTED_REASON:", segments["segmented_reason"])
    print("CLOCK_PAIR:", data["clock_pair_status"])
    print("ARTIFACT LINKAGE UNVERIFIED; RELEASE INCONCLUSIVE.")
    print("NO-TRADE PROOF: NOT ESTABLISHED BY LOG PAIR.")


def action(choice, paths, input_fn=input):
    if choice == "1":
        print("MANIFEST: PRESENT; installed EX5 paths: PRESENT.")
        print("BEFORE:", "PRESENT" if (paths["private_dir"] / BEFORE).is_file() else "MISSING")
        print("AFTER:", "PRESENT" if (paths["private_dir"] / AFTER).is_file() else "MISSING")
        print("DISK HASHES: NOT CHECKED BY STATUS.")
    elif choice == "2":
        _verification(paths)
    elif choice == "3":
        _terminal_closed()
        _verification(paths, "BEFORE")
    elif choice == "4":
        _terminal_closed()
        if not (paths["private_dir"] / BEFORE).is_file():
            raise ManagerError("BEFORE receipt missing. AFTER refused.")
        if input_fn("Demo observation-only session completed AFTER BEFORE? Type YES: ").strip() != "YES":
            raise ManagerError("AFTER cancelled; session not confirmed.")
        _verification(paths, "AFTER")
    elif choice == "5":
        before = paths["private_dir"] / BEFORE
        after = paths["private_dir"] / AFTER
        if not before.is_file() or not after.is_file():
            raise ManagerError("Both private receipts required.")
        output = _run([sys.executable, str(COMPARATOR),
                       "--before", str(before), "--after", str(after)])
        try:
            result = json.loads(output)
        except ValueError as exc:
            raise ManagerError("Comparator output invalid.") from exc
        if result != {"disk_continuity": "DISK_CONTINUITY_MATCH",
                      "runtime_identity": "UNVERIFIED", "release_gate": "INCONCLUSIVE"}:
            raise ManagerError("Unexpected comparator result.")
        print("DISK_CONTINUITY_MATCH; RUNTIME IDENTITY UNVERIFIED; RELEASE INCONCLUSIVE.")
    elif choice == "6":
        _run([sys.executable, "-m", "unittest", "discover", "-s",
              str(ROOT / "research" / "python" / "tests"), "-p", "test_*.py"], timeout=180)
        print("PYTHON REGRESSION PASS.")
    elif choice == "8":
        _run(["powershell.exe", "-NoProfile", "-NonInteractive", "-File",
              str(ROOT / "tests" / "test-mql5-artifacts.ps1")], timeout=180)
        print("POWERSHELL SYNTHETIC TESTS PASS.")
    elif choice == "9":
        review_log_pair(input_fn)
    else:
        raise ManagerError("Unknown menu choice.")

def main():
    print("FX-EA Evidence Manager V1 - local disk evidence only")
    if os.name != "nt":
        print("Windows host required.")
        return 2
    while True:
        print("\n1 Status | 2 Verify EX5 | 3 BEFORE | 4 AFTER | 5 Compare | 6 Python tests | 7 Configure | 8 PowerShell tests | 9 Review private logs | 0 Exit")
        try:
            choice = input("Select: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nEXIT")
            return 0
        if choice == "0":
            return 0
        try:
            if choice == "7":
                configure()
            else:
                action(choice, load_config())
        except ManagerError as exc:
            # Errors are fixed-status or generic. Do not display private paths.
            print("REJECTED:", str(exc))
        except (OSError, ValueError):
            print("REJECTED: local evidence operation failed.")
if __name__ == "__main__":
    raise SystemExit(main())
