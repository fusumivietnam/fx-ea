"""Private bounded marker segmentation, not authenticated terminal sessions (#15).

Never expose private timestamps, raw messages, counts or inferred process IDs.
"""
from journal_evidence import terminal_type
from mt5_evidence import SOURCE, INIT, OBS, SYNC
from session_coverage import _rows

def assess_segments(experts: str, journal: str, *, snapshot_structure: str,
                    clock_pair_status: str) -> dict:
    outcome = "SEGMENTS_UNVERIFIED"
    if (snapshot_structure == "STRUCTURAL_CANDIDATE"
            and clock_pair_status == "CANDIDATE"):
        try:
            jrows = list(_rows(journal))
            erows = list(_rows(experts))
            intervals = []
            open_start = None
            recognized = False
            ambiguous = False
            for clock, src, message in jrows:
                if src != "Terminal":
                    continue
                label = terminal_type(message)
                if label == "terminal_start":
                    recognized = True
                    if open_start is not None:
                        ambiguous = True
                    open_start = clock
                elif label in ("terminal_stop", "terminal_shutdown"):
                    recognized = True
                    if open_start is None or clock <= open_start:
                        ambiguous = True
                    else:
                        intervals.append((open_start, clock))
                    open_start = None
            if open_start is not None:
                ambiguous = True
            if recognized:
                outcome = "SEGMENTS_PARTIAL"
                required = {"init", "obs", "sync"}
                covered = [set() for _ in intervals]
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
                        ambiguous = True
                    else:
                        covered[matching[0]].add(kind)
                if intervals and not ambiguous and all(required <= kinds for kinds in covered):
                    outcome = "SEGMENTS_ALIGNED"
        except (ValueError, TypeError):
            outcome = "SEGMENTS_UNVERIFIED"
    return {"segmented_coverage": outcome, "snapshot_completeness": "UNVERIFIED"}
