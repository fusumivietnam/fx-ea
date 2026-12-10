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
PERF_FIELDS = ("entries", "completed", "early_exit", "overruns", "total_us",
               "max_us", "market_us", "checkpoint_us", "sync_us", "logging_us")
PERF = re.compile("FXPERF " + " ".join(k + r"=(\d{1,20})" for k in PERF_FIELDS))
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

def _statistics(values: list[int]) -> dict:
    """Nearest-rank P95 and floor mean of supplied integer samples."""
    n = len(values)
    if not n:
        return dict(samples=0, min=None, max=None, mean_floor=None, p95=None)
    ordered = sorted(values)
    return dict(samples=n, min=ordered[0], max=ordered[-1],
                mean_floor=sum(ordered)//n, p95=ordered[(95*n+99)//100-1])

def _add_performance(target: dict, values) -> None:
    row = dict(zip(PERF_FIELDS, map(int, values)))
    n, done, early, over, total, maximum, market, checkpoint, sync, logging = row.values()
    threshold = 2_000_000
    if (any(v >= 2**64 for v in row.values()) or not 1 <= n <= 60
            or done + early != n or over > n
            or not maximum <= total <= n * maximum
            or sum((market, checkpoint, sync, logging)) > total
            or (over == 0 and maximum >= threshold)
            or (over > 0 and maximum < threshold)
            or (over > 0 and total < maximum + (over - 1) * threshold)
            or total > over * maximum + (n - over) * min(maximum, threshold - 1)):
        raise ValueError("invalid performance window")
    target["windows"] += 1
    for key, value in row.items():
        if key == "max_us":
            target[key] = max(target[key] or 0, value)
        else:
            target[key] += value

def _clock_ms(value: str):
    """Strict daily log clock, not the server bar clock."""
    if not re.fullmatch(r"[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3}", value):
        return None
    h, m, sec, ms = map(int, re.split("[:.]", value))
    if h >= 24 or m >= 60 or sec >= 60:
        return None
    return ((h * 60 + m) * 60 + sec) * 1000 + ms

def _performance():
    return dict.fromkeys(PERF_FIELDS, 0) | {"windows": 0, "max_us": None}

def _gap_statistics(values: list[int]) -> dict:
    return _statistics(values) | {"total_minutes": sum(values)}

def _alignment_outcomes() -> dict:
    return dict.fromkeys(("repeated", "matched", "no_observations",
                          "fewer_observations", "excess_observations"), 0)

def _alignment_outcome(repeated: bool, observed: int, expected: int) -> str:
    if repeated:
        return "repeated"
    if observed == expected:
        return "matched"
    if observed == 0:
        return "no_observations"
    return "fewer_observations" if observed < expected else "excess_observations"

NATIVE_SOURCE = re.compile(r"FxCoreTests \([^()\r\n\t]{1,128}\)")
NATIVE_NAMES = ("aligned", "delayed", "invalid", "buy geometry", "invalid stop",
                "sell geometry", "missing identifier", "execution disabled",
                "empty state key", "invalid state key", "perf reset", "perf outcomes",
                "perf threshold", "perf phase totals", "perf window ready", "perf window reset")
NATIVE_CHECK = re.compile(r"FXTEST (PASS|FAIL) (.+)")
NATIVE_SUMMARY = re.compile(r"FXTEST SUMMARY checks=([0-9]{1,2}) failures=([0-9]{1,2})")

class NativeEvidence:
    """Candidate runs only; no start marker, return code or binary identity."""
    def __init__(self):
        self.pending = {}
        self.runs = []
        self.malformed = 0

    def consume(self, source: str, message: str) -> None:
        if not NATIVE_SOURCE.fullmatch(source) or not message.startswith("FXTEST"):
            return
        state = self.pending.setdefault(source, {"names": [], "checks": 0,
                                                "failures": 0, "malformed": 0})
        check = NATIVE_CHECK.fullmatch(message)
        if check and check[2] in NATIVE_NAMES:
            state["checks"] += 1
            state["failures"] += int(check[1] == "FAIL")
            if len(state["names"]) < 16:
                state["names"].append(check[2])
            return
        summary = NATIVE_SUMMARY.fullmatch(message)
        if summary:
            checks, failures = map(int, summary.groups())
            if 1 <= checks <= 16 and 0 <= failures <= checks:
                self.finish(source, checks, failures)
                return
        state["malformed"] += 1
        self.malformed += 1
        if message.startswith("FXTEST SUMMARY"):
            self.finish(source)

    def finish(self, source: str, checks=None, failures=None) -> None:
        state = self.pending.pop(source)
        observed = state["checks"]
        names = tuple(state["names"])
        suite = "UNKNOWN"
        if observed == 10 and names == NATIVE_NAMES[:10]:
            suite = "CORE_10"
        elif observed == 16 and names == NATIVE_NAMES:
            suite = "EXTENDED_16"
        status = "INCONCLUSIVE"
        if (suite != "UNKNOWN" and not state["malformed"] and checks == observed
                and failures == state["failures"]):
            status = "FAIL" if failures else "PASS"
        self.runs.append(dict(run_id=len(self.runs)+1, suite=suite, status=status,
                              observed_checks=observed, observed_failures=state["failures"],
                              reported_checks=checks, reported_failures=failures,
                              malformed_event_count=state["malformed"]))

    def end_snapshot(self) -> None:
        for source in list(self.pending):
            self.finish(source)

    def report(self) -> dict:
        return dict(runs=self.runs, run_count=len(self.runs),
                    pass_candidates=sum(r["status"] == "PASS" for r in self.runs),
                    fail_candidates=sum(r["status"] == "FAIL" for r in self.runs),
                    inconclusive_candidates=sum(r["status"] == "INCONCLUSIVE" for r in self.runs),
                    malformed_event_count=self.malformed)

def analyze(text: str) -> dict:
    return analyze_snapshots([text])

def analyze_snapshots(snapshots) -> dict:
    """Ordered, nonoverlapping snapshots from one operator-selected terminal."""
    counts = dict.fromkeys(COUNTS + ("unscoped_alignment_candidates",
                           "unscoped_duplicate_candidates",
                           "unscoped_repeated_sync_candidates"), 0)
    sessions = {}
    unscoped = {}
    snapshot_count = 0
    native = NativeEvidence()
    performance = _performance()
    segments = []
    active = {}
    scoped_latency = []
    unscoped_latency = []
    unavailable = 0
    gaps = []
    segment_gaps = {}
    outcomes = _alignment_outcomes()
    scoped_outcomes = _alignment_outcomes()
    unscoped_outcomes = _alignment_outcomes()

    def segment(source, scoped=False):
        if source not in active:
            report = dict.fromkeys(("observation_count", "synchronization_count",
                "alignment_candidates", "duplicate_candidates", "repeated_sync_candidates",
                "gap_count", "slow_cycle_count", "state_fault_count",
                "latency_unavailable_candidates"), 0)
            report.update(segment_id=len(segments)+1, scoped=scoped,
                          performance=_performance(), alignment_outcomes=_alignment_outcomes())
            segment_gaps[report['segment_id']] = []
            active[source] = (report, {}, [])
            segments.append(active[source])
        return active[source]

    def observation_clock(clocks, stamp, clock, duplicate):
        # Track only first/last clock and file ordinal, not raw log records.
        first, last, file, invalid = clocks.get(stamp, (clock, clock, snapshot_count, False))
        invalid = (invalid or duplicate or file != snapshot_count or clock is None
                   or last is None or clock < last)
        clocks[stamp] = (first, clock, file, invalid)

    def sync_latency(report, clocks, samples, stamp, clock, scoped):
        nonlocal unavailable
        first, last, file, invalid = clocks.get(stamp, (None, None, 0, True))
        if invalid or file != snapshot_count or clock is None or last is None or clock < last:
            unavailable += 1
            report["latency_unavailable_candidates"] += 1
            return
        elapsed = clock - first
        samples.append(elapsed)
        (scoped_latency if scoped else unscoped_latency).append(elapsed)
    scoped_slow = []
    unscoped_slow = []
    def complete_lines():
        nonlocal snapshot_count
        for text in snapshots:
            snapshot_count += 1
            lines = text.splitlines()
            if text and not text.endswith(("\n", "\r")):
                counts["truncated_tail_count"] += 1
                lines.pop()
            yield from lines
            native.end_snapshot()
    for line in complete_lines():
        fields = line.split("\t", 4)
        if len(fields) == 5:
            native.consume(fields[3], fields[4])
        if len(fields) != 5 or not SOURCE.fullmatch(fields[3]):
            counts["ignored_line_count"] += 1
            continue
        source, message = fields[3:]
        if message == INIT:
            counts["session_count"] += 1
            sessions[source] = ({}, set())
            unscoped.pop(source, None)
            active.pop(source, None)
            segment(source, True)
            continue
        if message in FAULTS:
            counts["state_fault_count"] += 1
            segment(source)[0]["state_fault_count"] += 1
            active.pop(source, None)
            sessions.pop(source, None)
            unscoped.pop(source, None)
            continue
        if message == "FXSTATE exclusive observation lock unavailable":
            counts["lock_rejection_count"] += 1
            continue
        state = sessions.get(source)
        scoped = state is not None
        try:
            if m := OBS.fullmatch(message):
                symbol, stamp = m.groups()
                _time(stamp)
                counts["observation_count"] += 1
                report, clocks, _ = segment(source, scoped)
                report["observation_count"] += 1
                if not scoped:
                    counts["unscoped_observations"] += 1
                    state = unscoped.setdefault(source, ({}, set()))
                observed, _ = state
                symbols = observed.setdefault(stamp, set())
                duplicate = symbol in symbols
                observation_clock(clocks, stamp, _clock_ms(fields[2]), duplicate)
                if duplicate:
                    report["duplicate_candidates"] += 1
                    key = "duplicate_observations" if scoped else "unscoped_duplicate_candidates"
                    counts[key] += 1
                symbols.add(symbol)
            elif m := SYNC.fullmatch(message):
                stamp, expected = m.groups()
                _time(stamp)
                n = int(expected)
                if not 1 <= n <= 32:
                    raise ValueError
                counts["synchronization_count"] += 1
                report, clocks, samples = segment(source, scoped)
                report["synchronization_count"] += 1
                if not scoped:
                    counts["incomplete_alignment_count"] += 1
                    state = unscoped.setdefault(source, ({}, set()))
                observed, synced = state
                outcome = _alignment_outcome(stamp in synced, len(observed.get(stamp, ())), n)
                outcomes[outcome] += 1
                (scoped_outcomes if scoped else unscoped_outcomes)[outcome] += 1
                report["alignment_outcomes"][outcome] += 1
                if outcome == "repeated":
                    report["repeated_sync_candidates"] += 1
                    key = "repeated_sync_count" if scoped else "unscoped_repeated_sync_candidates"
                    counts[key] += 1
                elif outcome == "matched":
                    key = "complete_alignment_candidates" if scoped else "unscoped_alignment_candidates"
                    counts[key] += 1
                    report["alignment_candidates"] += 1
                    sync_latency(report, clocks, samples, stamp, _clock_ms(fields[2]), scoped)
                elif scoped:
                    counts["incomplete_alignment_count"] += 1
                synced.add(stamp)
            elif m := GAP.fullmatch(message):
                _, previous, latest = m.groups()
                delta = _time(latest) - _time(previous)
                minutes = delta.days * 1440 + delta.seconds // 60
                if minutes <= 0:
                    raise ValueError
                counts["gap_count"] += 1
                report = segment(source, scoped)[0]
                report["gap_count"] += 1
                gaps.append(minutes)
                segment_gaps[report["segment_id"]].append(minutes)
            elif m := SLOW.fullmatch(message):
                elapsed, count = map(int, m.groups())
                if not 2000 <= elapsed < 2**64 or not 1 <= count < 2**64:
                    raise ValueError
                counts["slow_cycle_count"] += 1
                segment(source, scoped)[0]["slow_cycle_count"] += 1
                (scoped_slow if scoped else unscoped_slow).append(elapsed)
            elif m := PERF.fullmatch(message):
                _add_performance(performance, m.groups())
                _add_performance(segment(source, scoped)[0]["performance"], m.groups())
            elif message.startswith(("FXOBS", "FXSYNC", "FXGAP", "FXSLOW", "FXPERF", "FXSTATE", "FX-EA")):
                counts["malformed_event_count"] += 1
            else:
                counts["ignored_line_count"] += 1
        except ValueError:
            counts["malformed_event_count"] += 1
    return {"schema_version": 7, "performance": performance,
            "native_tests": native.report(),
            "gap_duration_minutes": _gap_statistics(gaps),
            "alignment_outcomes": outcomes,
            "scoped_alignment_outcomes": scoped_outcomes,
            "unscoped_alignment_outcomes": unscoped_outcomes,
            "segments": [report | {"sync_latency_ms": _statistics(samples),
                          "gap_duration_minutes": _gap_statistics(segment_gaps[report["segment_id"]])}
                         for report, _, samples in segments],
            "scoped_sync_latency_ms": _statistics(scoped_latency),
            "unscoped_sync_latency_ms": _statistics(unscoped_latency),
            "latency_unavailable_candidates": unavailable, "snapshot_count": snapshot_count, **counts,
            "slow_elapsed_ms": _statistics(scoped_slow + unscoped_slow),
            "scoped_slow_elapsed_ms": _statistics(scoped_slow),
            "unscoped_slow_elapsed_ms": _statistics(unscoped_slow),
            "artifact_linkage": "UNVERIFIED",
            "release_gate": "INCONCLUSIVE"}

def read_snapshots(paths, limit=LIMIT):
    if not 1 <= len(paths) <= 7:
        raise ValueError("invalid snapshot count")
    seen = set()
    texts = []
    remaining = limit
    for path in paths:
        resolved = path.resolve(strict=True)
        if resolved in seen or not resolved.is_file():
            raise ValueError("duplicate or invalid snapshot")
        seen.add(resolved)
        with resolved.open("rb") as stream:
            raw = stream.read(remaining+1)
        if not raw:
            raise ValueError("empty snapshot")
        texts.append(decode_snapshot(raw, remaining))
        remaining -= len(raw)
    return texts

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Analyze ordered private Experts snapshots from one terminal")
    parser.add_argument("snapshot", nargs="+", type=Path)
    parser.add_argument("--consecutive", action="store_true",
                        help="assert ordered consecutive nonoverlapping snapshots")
    args = parser.parse_args(argv)
    try:
        if len(args.snapshot) > 1 and not args.consecutive:
            raise ValueError("multi-file continuity assertion required")
        report = analyze_snapshots(read_snapshots(args.snapshot))
    except (OSError, ValueError):
        print("Evidence input rejected; inspect snapshot locally.", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
