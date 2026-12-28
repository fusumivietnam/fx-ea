"""Conservative observed MT5 session-marker coverage for private paired logs.

Reason is a fixed diagnostic of recognized entries only, not an exhaustive
session, loaded EX5, broker account, log-flush or no-trade proof.
"""
from journal_evidence import terminal_type
from mt5_evidence import _clock_ms, SOURCE, INIT, OBS, SYNC

def _rows(text):
    previous = None
    for line in text.splitlines():
        parts = line.split("\t", 4)
        if len(parts) != 5:
            raise ValueError("malformed row")
        clock = _clock_ms(parts[2])
        if clock is None or (previous is not None and clock < previous):
            raise ValueError("invalid or regressing clock")
        previous = clock
        yield clock, parts[3], parts[4]

def assess_session(experts: str, journal: str, *, snapshot_structure: str,
                   clock_pair_status: str) -> dict:
    outcome, reason = "COVERAGE_UNVERIFIED", "INPUT_UNVERIFIED"
    if (snapshot_structure == "STRUCTURAL_CANDIDATE"
            and clock_pair_status == "CANDIDATE"):
        try:
            jrows = list(_rows(journal))
            erows = list(_rows(experts))
            starts = [t for t, src, msg in jrows if src == "Terminal"
                      and terminal_type(msg) == "terminal_start"]
            ends = [t for t, src, msg in jrows if src == "Terminal"
                    and terminal_type(msg) in ("terminal_stop", "terminal_shutdown")]
            if not starts and not ends:
                reason = "NO_BOUNDARIES"
            elif not starts:
                outcome, reason = "COVERAGE_INCOMPLETE", "MISSING_START"
            elif not ends:
                outcome, reason = "COVERAGE_INCOMPLETE", "MISSING_END"
            elif len(starts) != 1 or len(ends) != 1:
                outcome, reason = "COVERAGE_INCOMPLETE", "MULTIPLE_SESSIONS"
            elif starts[0] >= ends[0]:
                outcome, reason = "COVERAGE_INCOMPLETE", "BOUNDARY_ORDER_INVALID"
            else:
                outcome = "COVERAGE_INCOMPLETE"
                observed = []
                for clock, src, msg in erows:
                    if SOURCE.fullmatch(src):
                        kind = ("init" if msg == INIT else
                                "obs" if OBS.fullmatch(msg) else
                                "sync" if SYNC.fullmatch(msg) else None)
                        if kind is not None:
                            observed.append((clock, kind))
                kinds = {kind for _, kind in observed}
                if not {"init", "obs", "sync"} <= kinds:
                    reason = "MISSING_EA_EVENTS"
                elif not all(starts[0] < clock < ends[0] for clock, _ in observed):
                    reason = "EVENT_OUTSIDE_SESSION"
                else:
                    outcome, reason = "COVERAGE_CANDIDATE", "MARKERS_ALIGNED"
        except (ValueError, TypeError):
            outcome, reason = "COVERAGE_UNVERIFIED", "INPUT_UNVERIFIED"
    return {"session_coverage": outcome, "session_coverage_reason": reason,
            "snapshot_completeness": "UNVERIFIED"}
