"""Read-only Journal evidence; observed intervals are not verified outages."""
import argparse
import json
from pathlib import Path
import re
import sys

from mt5_evidence import _clock_ms, _statistics, read_snapshots

LOSS = re.compile(r"'([0-9]{1,20})': connection to ([^'\t\r\n]{1,128}) lost")
AUTH = re.compile(r"'([0-9]{1,20})': authorized on ([^'\t\r\n]{1,128}) through [^\t\r\n]{1,256} \(ping: [0-9]{1,9}(?:\.[0-9]{1,6})? ms, build [0-9]{1,10}\)")
START = re.compile(r"[^\t\r\n]{1,128} build [0-9]{1,10} started for [^\t\r\n]{1,128}")
STOP = re.compile(r"stopped with -?[0-9]{1,10}")
SHUTDOWN = re.compile(r"shutdown with -?[0-9]{1,10}")
SCRIPT = re.compile(r"script FxCoreTests \([^()\t\r\n]{1,128}\) (loaded successfully|removed(?: \(result code (-?[0-9]{1,10})\))?)")


# Observed-shape classifiers are not proofs of a lifecycle transition.
TERMINAL_ENVIRONMENT = re.compile(
    r"Windows (?:10|11) build [0-9]{4,10}, [^\t\r\n]{1,384}, GMT[+-][0-9]{1,2}(?::[0-9]{2})?"
)
TERMINAL_DATA_PATH = re.compile(
    r"[A-Za-z]:\\(?:[^\\\t\r\n]{1,100}\\)*MetaQuotes\\Terminal\\[0-9A-Fa-f]{32}"
)

def terminal_type(message):
    for pattern, label in ((START, "terminal_start"), (STOP, "terminal_stop"),
                           (SHUTDOWN, "terminal_shutdown"),
                           (TERMINAL_ENVIRONMENT, "terminal_environment"),
                           (TERMINAL_DATA_PATH, "terminal_data_path")):
        if pattern.fullmatch(message):
            return label
    return "terminal_other"

def script_action(message):
    match = SCRIPT.fullmatch(message)
    if match is None:
        return None
    if match[1] == "loaded successfully":
        return "loaded" if match[2] is None else None
    if match[2] is not None and not -(2**31) <= int(match[2]) < 2**31:
        return None
    return "removed"

SCRIPT_OTHER = re.compile(r"script FxCoreTests \([^()\t\r\n]{1,128}\) [^\t\r\n]+")
# Fixed lexical hints only; never promote these to connection events.
HINTS = (
    ("authorization", r"authorization|authorized|authentication"),
    ("connection", r"connection|connected|disconnected|disconnect|reconnect|reconnected"),
    ("synchronization", r"synchronization|synchronized|synchronizing"),
    ("access_point", r"access point"),
    ("latency", r"ping|latency"),
    ("account", r"account"),
)
HINT_PATTERNS = tuple((label, re.compile(r"\b(?:" + pattern + r")\b", re.ASCII | re.IGNORECASE))
                      for label, pattern in HINTS)

def _network_hint(message: str) -> str:
    for label, pattern in HINT_PATTERNS:
        if pattern.search(message):
            return label
    return "other"

def analyze_journal(snapshots, *, _interval_sink=None) -> dict:
    counts = dict.fromkeys(("snapshot_count", "connection_loss_count",
        "authorization_count", "paired_candidates", "invalid_clock_count",
        "clock_regression_count", "unknown_network_count", "ignored_line_count",
        "truncated_tail_count", "terminal_start_count", "terminal_stop_count",
        "terminal_shutdown_count", "native_script_load_count",
        "native_script_remove_count", "native_script_other_count", "network_record_count"), 0)
    diagnostics = dict.fromkeys(tuple(label for label, _ in HINTS) + ("other",), 0)
    intervals = []
    for text in snapshots:
        counts["snapshot_count"] += 1
        pending = None
        previous = None
        lines = text.splitlines()
        if text and not text.endswith(("\n", "\r")):
            lines.pop()
            counts["truncated_tail_count"] += 1
        for line in lines:
            fields = line.split("\t", 4)
            if len(fields) != 5:
                pending = None
                counts["ignored_line_count"] += 1
                continue
            clock = _clock_ms(fields[2])
            valid_clock = clock is not None
            if not valid_clock:
                counts["invalid_clock_count"] += 1
                pending = None
            elif previous is not None and clock < previous:
                counts["clock_regression_count"] += 1
                pending = None
                valid_clock = False
            previous = clock
            source, message = fields[3:]
            if source == "Network":
                counts["network_record_count"] += 1
                loss = LOSS.fullmatch(message)
                auth = AUTH.fullmatch(message)
                if loss:
                    counts["connection_loss_count"] += 1
                    if pending is not None:
                        # Ambiguous overlapping loss; do not guess a start.
                        pending = (None, None)
                    elif valid_clock:
                        pending = (loss.groups(), clock)
                elif auth:
                    counts["authorization_count"] += 1
                    if valid_clock and pending is not None and pending[0] == auth.groups():
                        intervals.append(clock - pending[1])
                        if _interval_sink is not None:
                            _interval_sink(pending[1], clock)
                        counts["paired_candidates"] += 1
                    pending = None
                else:
                    counts["unknown_network_count"] += 1
                    diagnostics[_network_hint(message)] += 1
                    pending = None
            elif source == "Terminal":
                if START.fullmatch(message):
                    counts["terminal_start_count"] += 1
                elif STOP.fullmatch(message):
                    counts["terminal_stop_count"] += 1
                elif SHUTDOWN.fullmatch(message):
                    counts["terminal_shutdown_count"] += 1
                else:
                    counts["ignored_line_count"] += 1
                # Any terminal message may mark an unrecognized lifecycle transition.
                pending = None
            elif source == "Scripts" and (action := script_action(message)):
                key = "native_script_load_count" if action == "loaded" else "native_script_remove_count"
                counts[key] += 1
            else:
                if source == "Scripts" and SCRIPT_OTHER.fullmatch(message):
                    counts["native_script_other_count"] += 1
                counts["ignored_line_count"] += 1
    return {"journal_schema_version": 2, **counts,
            "unknown_network_diagnostics": diagnostics,
            "unmatched_loss_count": counts["connection_loss_count"] - counts["paired_candidates"],
            "unmatched_authorization_count": counts["authorization_count"] - counts["paired_candidates"],
            "connection_interval_ms": _statistics(intervals),
            "artifact_linkage": "UNVERIFIED",
            "release_gate": "INCONCLUSIVE"}

def main(argv=None):
    parser = argparse.ArgumentParser(description="Analyze explicit private platform Journal snapshots")
    parser.add_argument("snapshot", nargs="+", type=Path)
    parser.add_argument("--consecutive", action="store_true",
                        help="assert ordered consecutive nonoverlapping snapshots")
    args = parser.parse_args(argv)
    try:
        if len(args.snapshot) > 1 and not args.consecutive:
            raise ValueError("continuity assertion required")
        report = analyze_journal(read_snapshots(args.snapshot))
    except (OSError, ValueError):
        print("Journal input rejected; inspect snapshot locally.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
