"""Private marker-segment diagnostics; no authenticated MT5 session proof (#15).

No private timestamps, raw messages, account data, paths, hashes or counts
escape this pure function. Reason precedence is specified in EVIDENCE_PIPELINE.
"""
from journal_evidence import terminal_type
from mt5_evidence import SOURCE, INIT, OBS, SYNC
from session_coverage import _rows


def assess_segments(experts: str, journal: str, *, snapshot_structure: str,
                    clock_pair_status: str) -> dict:
    outcome, reason = "SEGMENTS_UNVERIFIED", "INPUT_UNVERIFIED"
    if (snapshot_structure == "STRUCTURAL_CANDIDATE"
            and clock_pair_status == "CANDIDATE"):
        try:
            jrows = list(_rows(journal))
            erows = list(_rows(experts))
            intervals = []
            open_start = None
            recognized = False
            overlap = False
            orphan = False
            for clock, src, message in jrows:
                if src != "Terminal":
                    continue
                label = terminal_type(message)
                if label == "terminal_start":
                    recognized = True
                    if open_start is not None:
                        overlap = True
                        # Do not silently claim a matched interval for this pair.
                    else:
                        open_start = clock
                elif label in ("terminal_stop", "terminal_shutdown"):
                    recognized = True
                    if open_start is None or clock <= open_start:
                        orphan = True
                    elif not overlap:
                        intervals.append((open_start, clock))
                    open_start = None
            if open_start is not None:
                orphan = True
            if not recognized:
                reason = "NO_BOUNDARIES"
            elif overlap:
                outcome, reason = "SEGMENTS_PARTIAL", "OVERLAPPING_START"
            elif orphan:
                outcome, reason = "SEGMENTS_PARTIAL", "ORPHAN_BOUNDARY"
            else:
                outcome = "SEGMENTS_PARTIAL"
                covered = [set() for _ in intervals]
                event_outside = False
                for clock, src, message in erows:
                    if not SOURCE.fullmatch(src):
                        continue
                    kind = ("init" if message == INIT else
                            "obs" if OBS.fullmatch(message) else
                            "sync" if SYNC.fullmatch(message) else None)
                    if kind is None:
                        continue
                    matching = [i for i, (start, end) in enumerate(intervals)
                                if start < clock < end]
                    if len(matching) != 1:
                        event_outside = True
                    else:
                        covered[matching[0]].add(kind)
                if event_outside:
                    reason = "EVENT_OUTSIDE_SEGMENTS"
                elif not intervals or any(
                        not {"init", "obs", "sync"} <= kinds for kinds in covered):
                    reason = "MISSING_SEGMENT_EVENTS"
                else:
                    outcome, reason = "SEGMENTS_ALIGNED", "MARKERS_ALIGNED"
        except (ValueError, TypeError):
            outcome, reason = "SEGMENTS_UNVERIFIED", "INPUT_UNVERIFIED"
    return {"segmented_coverage": outcome, "segmented_reason": reason,
            "snapshot_completeness": "UNVERIFIED"}
