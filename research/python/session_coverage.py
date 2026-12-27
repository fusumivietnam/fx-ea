"""Conservative observed MT5 session-marker coverage for private paired logs.

Never promote marker co-occurrence into exhaustive log, process, artifact or order proof.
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
    outcome = "COVERAGE_UNVERIFIED"
    if (snapshot_structure == "STRUCTURAL_CANDIDATE"
            and clock_pair_status == "CANDIDATE"):
        try:
            jrows = list(_rows(journal))
            erows = list(_rows(experts))
            starts = [t for t, src, msg in jrows if src == "Terminal"
                      and terminal_type(msg) == "terminal_start"]
            ends = [t for t, src, msg in jrows if src == "Terminal"
                    and terminal_type(msg) in ("terminal_stop", "terminal_shutdown")]
            # No boundaries => cannot say even partial scope is covered.
            if starts or ends:
                outcome = "COVERAGE_INCOMPLETE"
                if len(starts) == len(ends) == 1 and starts[0] < ends[0]:
                    start, end = starts[0], ends[0]
                    observed = []
                    for clock, src, msg in erows:
                        if SOURCE.fullmatch(src):
                            kind = ("init" if msg == INIT else
                                    "obs" if OBS.fullmatch(msg) else
                                    "sync" if SYNC.fullmatch(msg) else None)
                            if kind is not None:
                                observed.append((clock, kind))
                    kinds = {kind for _, kind in observed}
                    if ({"init", "obs", "sync"} <= kinds
                            and all(start < clock < end for clock, _ in observed)):
                        outcome = "COVERAGE_CANDIDATE"
        except (ValueError, TypeError):
            outcome = "COVERAGE_UNVERIFIED"
    return {"session_coverage": outcome, "snapshot_completeness": "UNVERIFIED"}
