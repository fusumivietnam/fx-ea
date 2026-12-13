"""Same-day log emission proximity; never causal or runtime proof."""
import argparse
from bisect import bisect_left, bisect_right
from datetime import datetime
import json
from pathlib import Path
import re
import sys

from journal_evidence import analyze_journal, START, STOP, SHUTDOWN, SCRIPT, SCRIPT_OTHER
from mt5_evidence import (LIMIT, SOURCE, GAP, SLOW, INIT, NATIVE_SOURCE,
                          NATIVE_SUMMARY, _clock_ms, _time, decode_snapshot)

AFTER_MS = 10_000
LIFECYCLE_MS = 60_000

def validate_paths(experts: Path, journal: Path):
    if (experts.name != journal.name or
            not re.fullmatch(r"[0-9]{8}\.log", experts.name) or
            experts.resolve() == journal.resolve()):
        raise ValueError("invalid snapshot pair")
    datetime.strptime(experts.stem, "%Y%m%d")

def _scan(text):
    lines = text.splitlines()
    valid = bool(text) and text.endswith(("\n", "\r"))
    if text and not valid:
        lines.pop()
    previous = None
    for line in lines:
        fields = line.split("\t", 4)
        if len(fields) != 5:
            valid = False
            continue
        clock = _clock_ms(fields[2])
        if clock is None or (previous is not None and clock < previous):
            valid = False
        previous = clock
        yield fields[3], fields[4], clock, None
    yield None, None, None, valid

REASON_OUTCOMES = {
    "invalid_clock_pair": "unavailable",
    "equal_lifecycle_boundary": "unavailable",
    "equal_terminal_boundary": "unavailable",
    "equal_candidate_clock": "unavailable",
    "multiple_candidates": "ambiguous",
    "single_candidate": "unique_candidate",
    "boundary_blocked": "no_candidate",
    "outside_window": "no_candidate",
    "no_matching_start": "no_candidate",
}

def _proximity(clock, starts, boundaries, valid, extra_boundaries=()):
    """Return one fixed reason for the V8.3 temporal classification."""
    if not valid:
        return "invalid_clock_pair"
    window_lower = clock - LIFECYCLE_MS
    lower = window_lower
    for markers, reason in ((boundaries, "equal_lifecycle_boundary"),
                            (extra_boundaries, "equal_terminal_boundary")):
        i = bisect_right(markers, clock)
        if i:
            last = markers[i-1]
            if last == clock:
                return reason
            lower = max(lower, last+1)
    end = bisect_left(starts, clock)
    if end < len(starts) and starts[end] == clock:
        return "equal_candidate_clock"
    count = end - bisect_left(starts, lower)
    if count > 1:
        return "multiple_candidates"
    if count == 1:
        return "single_candidate"
    if end > bisect_left(starts, window_lower):
        return "boundary_blocked"
    return "outside_window" if end else "no_matching_start"


BOUNDARY_TYPES = ("terminal_start", "terminal_stop", "terminal_shutdown",
                  "terminal_other", "script_removed", "script_other", "mixed_types")
TIE_TYPES = ("candidate_only", "primary_only", "terminal_only",
             "multiple_kinds", "none", "invalid_pair")

def _terminal_type(message):
    for pattern, label in ((START, "terminal_start"), (STOP, "terminal_stop"),
                           (SHUTDOWN, "terminal_shutdown")):
        if pattern.fullmatch(message):
            return label
    return "terminal_other"

def _contains_clock(markers, clock):
    i = bisect_left(markers, clock)
    return i < len(markers) and markers[i] == clock

def _tie_type(clock, starts, primary, extra, valid):
    if not valid:
        return "invalid_pair"
    hits = [label for markers, label in ((starts, "candidate_only"),
            (primary, "primary_only"), (extra, "terminal_only"))
            if _contains_clock(markers, clock)]
    return "multiple_kinds" if len(hits) > 1 else hits[0] if hits else "none"

def _boundary_type(clock, reason, primary, extra, primary_types, extra_types):
    if reason == "equal_lifecycle_boundary":
        labels = primary_types[clock]
    elif reason == "equal_terminal_boundary":
        labels = extra_types[clock]
    elif reason == "boundary_blocked":
        latest = []
        for markers, types in ((primary, primary_types), (extra, extra_types)):
            i = bisect_left(markers, clock)
            if i:
                latest.append((markers[i-1], types[markers[i-1]]))
        selected = max(t for t, _ in latest)
        labels = set().union(*(v for t, v in latest if t == selected))
    else:
        return None
    return next(iter(labels)) if len(labels) == 1 else "mixed_types"


def correlate(experts: str, journal: str) -> dict:
    events = []
    lifecycle_events = []
    startups = []
    terminal_boundaries = []
    all_terminal = []
    loads = {}
    script_boundaries = {}
    terminal_types = {}
    nonstart_types = {}
    script_types = {}
    valid_experts = False
    valid_journal = False
    for source, message, clock, status in _scan(experts):
        if status is not None:
            valid_experts = status
            continue
        if NATIVE_SOURCE.fullmatch(source):
            m = NATIVE_SUMMARY.fullmatch(message)
            if m:
                checks, failures = map(int, m.groups())
                if 1 <= checks <= 16 and failures <= checks:
                    lifecycle_events.append(("summary_script_load", clock, source[len('FxCoreTests '):]))
        if not SOURCE.fullmatch(source):
            continue
        if message == INIT:
            lifecycle_events.append(("init_startup", clock, None))
        try:
            if m := GAP.fullmatch(message):
                if _time(m[3]) <= _time(m[2]):
                    continue
                events.append(("gap", clock))
                lifecycle_events.append(("gap_startup", clock, None))
            elif m := SLOW.fullmatch(message):
                elapsed, count = map(int, m.groups())
                if 2000 <= elapsed < 2**64 and 1 <= count < 2**64:
                    events.append(("slow", clock))
        except ValueError:
            continue
    for source, message, clock, status in _scan(journal):
        if status is not None:
            valid_journal = status
            continue
        if clock is None:
            continue
        if source == "Terminal":
            all_terminal.append(clock)
            label = _terminal_type(message)
            terminal_types.setdefault(clock, set()).add(label)
            if label == "terminal_start":
                startups.append(clock)
            else:
                terminal_boundaries.append(clock)
                nonstart_types.setdefault(clock, set()).add(label)
        elif source == "Scripts" and SCRIPT_OTHER.fullmatch(message):
            chart = message[len("script FxCoreTests "):].split(")", 1)[0] + ")"
            m = SCRIPT.fullmatch(message)
            target = loads if m and m[1] == "loaded successfully" else script_boundaries
            target.setdefault(chart, []).append(clock)
            if target is script_boundaries:
                label = "script_removed" if m and m[1] == "removed" else "script_other"
                script_types.setdefault(chart, {}).setdefault(clock, set()).add(label)
    intervals = []
    analyze_journal([journal], _interval_sink=lambda a,b: intervals.append((a,b)))
    starts = [a for a,b in intervals]
    valid = valid_experts and valid_journal
    report = {k: dict.fromkeys(("inside","after","no_candidate","unavailable"),0)
              for k in ("gap","slow")}
    for kind, clock in events:
        outcome = "unavailable"
        if valid:
            i = bisect_right(starts, clock)-1
            outcome = "no_candidate"
            if i >= 0:
                end = intervals[i][1]
                if clock <= end:
                    outcome = "inside"
                elif clock-end <= AFTER_MS:
                    outcome = "after"
        report[kind][outcome] += 1
    lifecycle = {k: dict.fromkeys(("unique_candidate","ambiguous","no_candidate","unavailable"),0)
                 for k in ("init_startup","gap_startup","summary_script_load")}
    reasons = {k: dict.fromkeys(REASON_OUTCOMES, 0) for k in lifecycle}
    provenance = {k: dict.fromkeys(BOUNDARY_TYPES, 0) for k in lifecycle}
    ties = {k: dict.fromkeys(TIE_TYPES, 0) for k in lifecycle}
    for kind, clock, chart in lifecycle_events:
        if chart is None:
            candidates, primary, extra = startups, terminal_boundaries, ()
            primary_types, extra_types = nonstart_types, {}
        else:
            candidates = loads.get(chart, ())
            primary, extra = script_boundaries.get(chart, ()), all_terminal
            primary_types, extra_types = script_types.get(chart, {}), terminal_types
        reason = _proximity(clock, candidates, primary, valid, extra)
        reasons[kind][reason] += 1
        lifecycle[kind][REASON_OUTCOMES[reason]] += 1
        ties[kind][_tie_type(clock, candidates, primary, extra, valid)] += 1
        label = _boundary_type(clock, reason, primary, extra, primary_types, extra_types)
        if label is not None:
            provenance[kind][label] += 1
    return {"correlation_schema_version":4, "lifecycle_reason_schema_version":1,
            "lifecycle_boundary_schema_version":1,
            "lifecycle_boundary_provenance":provenance, "lifecycle_timestamp_ties":ties,
            "lifecycle_reasons":reasons, "lifecycle_window_ms":LIFECYCLE_MS,
            **lifecycle,
            "clock_pair_status":"CANDIDATE" if valid else "UNAVAILABLE",
            "paired_intervals":len(intervals),
            "after_window_ms":AFTER_MS, **report,
            "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE"}

def main(argv=None):
    p=argparse.ArgumentParser(description="Compare explicit private same-day log snapshots")
    p.add_argument("--experts",required=True,type=Path)
    p.add_argument("--journal",required=True,type=Path)
    p.add_argument("--same-terminal-clock",action="store_true")
    args=p.parse_args(argv)
    try:
        if not args.same_terminal_clock:
            raise ValueError("operator assertion required")
        validate_paths(args.experts,args.journal)
        if args.experts.samefile(args.journal):
            raise ValueError("same file")
        texts=[]
        remaining=LIMIT
        for path in (args.experts,args.journal):
            if not path.is_file():
                raise ValueError("invalid file")
            with path.open("rb") as stream:
                raw=stream.read(remaining+1)
            if not raw:
                raise ValueError("empty file")
            texts.append(decode_snapshot(raw,remaining))
            remaining-=len(raw)
        result=correlate(*texts)
    except (ValueError,OSError):
        print("Correlation input rejected; inspect snapshots locally.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
