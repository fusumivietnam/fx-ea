"""Offline, aggregate-only parser of explicitly selected MT5 Experts snapshots."""
import argparse
import codecs
from datetime import datetime
import json
from pathlib import Path
import re
import sys

LIMIT = 32 * 1024 * 1024
SOURCE = re.compile(r"ForexBots \([^()\r\n\t]{1,128}\)")
STAMP = r"(\d{4}\.\d{2}\.\d{2} \d{2}:\d{2})"
OBS = re.compile(r"FXOBS symbol=([^\s]{1,64}) bar="+STAMP+r" spread_points=\d{1,20}\.\d{2}")
SYNC = re.compile(r"FXSYNC bar="+STAMP+r" symbols=(\d{1,2})")
GAP = re.compile(r"FXGAP symbol=([^\s]{1,64}) previous="+STAMP+r" latest="+STAMP+r" \(session gap or missed observation\)")
SLOW = re.compile(r"FXSLOW elapsed_ms=(\d{1,20}) count=(\d{1,20})")
INIT = "FX-EA observation only; orders disabled"
FAULTS = {"FXSTATE checkpoint failure; observation stopped",
          "FXSTATE account context changed; observation stopped"}
COUNTS = ("session_count", "observation_count", "synchronization_count",
          "complete_alignment_candidates", "duplicate_observations", "gap_count",
          "slow_cycle_count", "state_fault_count", "lock_rejection_count",
          "malformed_event_count", "unscoped_observations",
          "incomplete_alignment_count", "truncated_tail_count",
          "repeated_sync_count", "ignored_line_count")

def decode_snapshot(raw: bytes, limit: int = LIMIT) -> str:
    if len(raw) > limit:
        raise ValueError("snapshot too large")
    encoding = "utf-16" if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)) else "utf-8-sig"
    try:
        result = raw.decode(encoding, errors="strict")
    except UnicodeError:
        raise ValueError("unsupported snapshot encoding") from None
    if "\x00" in result:
        raise ValueError("unexpected NUL")
    return result

def _time(value: str) -> datetime:
    return datetime.strptime(value, "%Y.%m.%d %H:%M")

def analyze(text: str) -> dict:
    counts = dict.fromkeys(COUNTS, 0)
    sessions = {}
    lines = text.splitlines()
    if text and not text.endswith(("\n", "\r")):
        counts["truncated_tail_count"] = 1
        lines.pop()
    for line in lines:
        fields = line.split("\t", 4)
        if len(fields) != 5 or not SOURCE.fullmatch(fields[3]):
            counts["ignored_line_count"] += 1
            continue
        source, message = fields[3:]
        if message == INIT:
            counts["session_count"] += 1
            sessions[source] = ({}, set())
            continue
        if message in FAULTS:
            counts["state_fault_count"] += 1
            sessions.pop(source, None)
            continue
        if message == "FXSTATE exclusive observation lock unavailable":
            counts["lock_rejection_count"] += 1
            continue
        state = sessions.get(source)
        try:
            if m := OBS.fullmatch(message):
                symbol, stamp = m.groups()
                _time(stamp)
                counts["observation_count"] += 1
                if state is None:
                    counts["unscoped_observations"] += 1
                else:
                    observed, _ = state
                    symbols = observed.setdefault(stamp, set())
                    if symbol in symbols:
                        counts["duplicate_observations"] += 1
                    symbols.add(symbol)
            elif m := SYNC.fullmatch(message):
                stamp, expected = m.groups()
                _time(stamp)
                n = int(expected)
                if not 1 <= n <= 32:
                    raise ValueError
                counts["synchronization_count"] += 1
                if state is None:
                    counts["incomplete_alignment_count"] += 1
                else:
                    observed, synced = state
                    if stamp in synced:
                        counts["repeated_sync_count"] += 1
                    elif len(observed.get(stamp, ())) == n:
                        counts["complete_alignment_candidates"] += 1
                    else:
                        counts["incomplete_alignment_count"] += 1
                    synced.add(stamp)
            elif m := GAP.fullmatch(message):
                _, previous, latest = m.groups()
                if _time(latest) <= _time(previous):
                    raise ValueError
                counts["gap_count"] += 1
            elif m := SLOW.fullmatch(message):
                elapsed, count = map(int, m.groups())
                if elapsed < 2000 or count < 1:
                    raise ValueError
                counts["slow_cycle_count"] += 1
            elif message.startswith(("FXOBS", "FXSYNC", "FXGAP", "FXSLOW", "FXSTATE", "FX-EA")):
                counts["malformed_event_count"] += 1
            else:
                counts["ignored_line_count"] += 1
        except ValueError:
            counts["malformed_event_count"] += 1
    return {"schema_version": 1, **counts, "artifact_linkage": "UNVERIFIED",
            "release_gate": "INCONCLUSIVE"}

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Analyze one private Experts snapshot offline")
    parser.add_argument("snapshot", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.snapshot.open("rb") as stream:
            raw = stream.read(LIMIT+1)
        report = analyze(decode_snapshot(raw))
    except (OSError, ValueError):
        print("Evidence input rejected; inspect snapshot locally.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
