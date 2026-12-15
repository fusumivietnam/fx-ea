"""Same-day log emission proximity; never causal or runtime proof."""
import argparse
import hashlib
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

# Provisional lexical hints, not verified lifecycle semantics.
UNKNOWN_HINTS = {
    "terminal_other": (
        ("error", r"error|failed|failure"),
        ("lifecycle", r"start|started|starting|stop|stopped|shutdown|restart|restarted|exit|exited"),
        ("update", r"update|updated|upgrade|build"),
        ("configuration", r"configuration|settings|options|profile"),
        ("environment", r"memory|disk|cpu|network|connection"),
    ),
    "script_other": (
        ("error", r"error|failed|failure"),
        ("removal", r"remove|removed|removing|unload|unloaded"),
        ("completion", r"complete|completed|finish|finished|exit|exited"),
        ("execution", r"start|started|running|executed|execution"),
        ("load", r"load|loaded|loading"),
    ),
}
UNKNOWN_PATTERNS = {
    source: tuple((label, re.compile(r"\b(?:" + pattern + r")\b",
                                    re.ASCII | re.IGNORECASE))
                  for label, pattern in pairs)
    for source, pairs in UNKNOWN_HINTS.items()
}

def _unknown_hint(source, message):
    for label, pattern in UNKNOWN_PATTERNS[source]:
        if pattern.search(message):
            return label
    return "other"

def _unknown_hint_counts():
    return {source: dict.fromkeys(tuple(label for label, _ in pairs)
                                 + ("other", "mixed_hints"), 0)
            for source, pairs in UNKNOWN_HINTS.items()}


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

def _selected_boundary(clock, reason, primary, extra):
    """Return selected clock and applicable lists, preserving V8.5 precedence."""
    if reason == "equal_lifecycle_boundary":
        return clock, (0,)
    if reason == "equal_terminal_boundary":
        return clock, (1,)
    if reason == "boundary_blocked":
        latest = []
        for index, markers in enumerate((primary, extra)):
            i = bisect_left(markers, clock)
            if i:
                latest.append((markers[i-1], index))
        selected = max(t for t, _ in latest)
        return selected, tuple(index for t, index in latest if t == selected)
    return None, ()

def _selected_labels(selected, indices, primary, extra):
    maps = (primary, extra)
    return set().union(*(maps[i].get(selected, ()) for i in indices))


def correlate(experts: str, journal: str, *, _selection_sink=None) -> dict:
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
    terminal_hints = {}
    script_hints = {}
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
                if label == "terminal_other":
                    terminal_hints.setdefault(clock, set()).add(_unknown_hint(label, message))
        elif source == "Scripts" and SCRIPT_OTHER.fullmatch(message):
            chart = message[len("script FxCoreTests "):].split(")", 1)[0] + ")"
            m = SCRIPT.fullmatch(message)
            target = loads if m and m[1] == "loaded successfully" else script_boundaries
            target.setdefault(chart, []).append(clock)
            if target is script_boundaries:
                label = "script_removed" if m and m[1] == "removed" else "script_other"
                script_types.setdefault(chart, {}).setdefault(clock, set()).add(label)
                if label == "script_other":
                    suffix = message.split(")", 1)[1].lstrip()
                    script_hints.setdefault(chart, {}).setdefault(clock, set()).add(_unknown_hint(label, suffix))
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
    hints = {k: _unknown_hint_counts() for k in lifecycle}
    for kind, clock, chart in lifecycle_events:
        if chart is None:
            candidates, primary, extra = startups, terminal_boundaries, ()
            primary_types, extra_types = nonstart_types, {}
            primary_hints, extra_hints = terminal_hints, {}
        else:
            candidates = loads.get(chart, ())
            primary, extra = script_boundaries.get(chart, ()), all_terminal
            primary_types, extra_types = script_types.get(chart, {}), terminal_types
            primary_hints, extra_hints = script_hints.get(chart, {}), terminal_hints
        reason = _proximity(clock, candidates, primary, valid, extra)
        reasons[kind][reason] += 1
        lifecycle[kind][REASON_OUTCOMES[reason]] += 1
        ties[kind][_tie_type(clock, candidates, primary, extra, valid)] += 1
        selected, indices = _selected_boundary(clock, reason, primary, extra)
        if indices:
            labels = _selected_labels(selected, indices, primary_types, extra_types)
            label = next(iter(labels)) if len(labels) == 1 else "mixed_types"
            provenance[kind][label] += 1
            if label in UNKNOWN_HINTS:
                selected_hints = _selected_labels(selected, indices, primary_hints, extra_hints)
                hint = next(iter(selected_hints)) if len(selected_hints) == 1 else "mixed_hints"
                hints[kind][label][hint] += 1
                if _selection_sink is not None:
                    _selection_sink(label, selected, chart if label == "script_other" else None)
    return {"correlation_schema_version":5, "lifecycle_reason_schema_version":1,
            "lifecycle_unknown_hint_schema_version":1,
            "lifecycle_unknown_boundary_hints":hints,
            "lifecycle_boundary_schema_version":1,
            "lifecycle_boundary_provenance":provenance, "lifecycle_timestamp_ties":ties,
            "lifecycle_reasons":reasons, "lifecycle_window_ms":LIFECYCLE_MS,
            **lifecycle,
            "clock_pair_status":"CANDIDATE" if valid else "UNAVAILABLE",
            "paired_intervals":len(intervals),
            "after_window_ms":AFTER_MS, **report,
            "artifact_linkage":"UNVERIFIED","release_gate":"INCONCLUSIVE"}

PRIVATE_REVIEW_LIMIT = 200

def _decode_pair(experts_raw, journal_raw):
    if not experts_raw or not journal_raw:
        raise ValueError("empty file")
    experts = decode_snapshot(experts_raw, LIMIT)
    journal = decode_snapshot(journal_raw, LIMIT-len(experts_raw))
    return experts, journal

def private_review(experts_raw: bytes, journal_raw: bytes) -> dict:
    """Private locators into exactly the decoded inputs; never emit raw text."""
    experts, journal = _decode_pair(experts_raw, journal_raw)
    selections = {}
    def collect(label, clock, chart):
        key = (label, clock, chart)
        selections[key] = selections.get(key, 0) + 1
    report = correlate(experts, journal, _selection_sink=collect)
    records = []
    total = 0
    for number, line in enumerate(journal.splitlines(), 1):
        if not selections:
            break
        fields = line.split("\t", 4)
        if len(fields) != 5:
            continue
        clock = _clock_ms(fields[2])
        source, message = fields[3:]
        if source == "Terminal" and _terminal_type(message) == "terminal_other":
            label, chart, content = "terminal_other", None, message
        elif source == "Scripts" and SCRIPT_OTHER.fullmatch(message) and not SCRIPT.fullmatch(message):
            label = "script_other"
            chart = message[len("script FxCoreTests "):].split(")", 1)[0] + ")"
            content = message.split(")", 1)[1].lstrip()
        else:
            continue
        count = selections.get((label, clock, chart), 0)
        if not count:
            continue
        total += 1
        if len(records) < PRIVATE_REVIEW_LIMIT:
            records.append({"journal_record":number, "type":label,
                            "hint":_unknown_hint(label, content), "attributions":count})
    return {"private_review_schema_version":1, "classification":"PRIVATE_LOCAL_ONLY",
            "snapshot_sha256":{"experts":hashlib.sha256(experts_raw).hexdigest(),
                               "journal":hashlib.sha256(journal_raw).hexdigest()},
            "selected_record_count":total, "selected_records":records,
            "selected_records_truncated":total > PRIVATE_REVIEW_LIMIT,
            "correlation":report}


def main(argv=None):
    p=argparse.ArgumentParser(description="Compare explicit private same-day log snapshots")
    p.add_argument("--experts",required=True,type=Path)
    p.add_argument("--journal",required=True,type=Path)
    p.add_argument("--same-terminal-clock",action="store_true")
    p.add_argument("--private-review",action="store_true",
                   help="private local output: input fingerprints and selected record locators; do not share")
    args=p.parse_args(argv)
    try:
        if not args.same_terminal_clock:
            raise ValueError("operator assertion required")
        validate_paths(args.experts,args.journal)
        if args.experts.samefile(args.journal):
            raise ValueError("same file")
        snapshots=[]
        remaining=LIMIT
        for path in (args.experts,args.journal):
            if not path.is_file():
                raise ValueError("invalid file")
            with path.open("rb") as stream:
                raw=stream.read(remaining+1)
            if not raw:
                raise ValueError("empty file")
            if len(raw) > remaining:
                raise ValueError("snapshot too large")
            snapshots.append(raw)
            remaining-=len(raw)
        result=private_review(*snapshots) if args.private_review else correlate(*_decode_pair(*snapshots))
    except (ValueError,OSError):
        print("Correlation input rejected; inspect snapshots locally.",file=sys.stderr)
        return 2
    print(json.dumps(result,indent=2,sort_keys=True))
    return 0

if __name__=="__main__":
    raise SystemExit(main())
