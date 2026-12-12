"""Same-day log emission proximity; never causal or runtime proof."""
import argparse
from bisect import bisect_right
from datetime import datetime
import json
from pathlib import Path
import re
import sys

from journal_evidence import analyze_journal
from mt5_evidence import LIMIT, SOURCE, GAP, SLOW, _clock_ms, _time, decode_snapshot

AFTER_MS = 10_000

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

def correlate(experts: str, journal: str) -> dict:
    events = []
    valid_experts = False
    valid_journal = False
    for source, message, clock, status in _scan(experts):
        if status is not None:
            valid_experts = status
            continue
        if not SOURCE.fullmatch(source):
            continue
        try:
            if m := GAP.fullmatch(message):
                if _time(m[3]) <= _time(m[2]):
                    continue
                events.append(("gap", clock))
            elif m := SLOW.fullmatch(message):
                elapsed, count = map(int, m.groups())
                if 2000 <= elapsed < 2**64 and 1 <= count < 2**64:
                    events.append(("slow", clock))
        except ValueError:
            continue
    for _, _, _, status in _scan(journal):
        if status is not None:
            valid_journal = status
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
    return {"correlation_schema_version":1,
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
