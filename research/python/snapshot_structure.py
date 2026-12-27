"""Bounded, necessary-only MT5 snapshot structural diagnostics (#15).

No log contents, times, paths or digests returned. STRUCTURAL_CANDIDATE is
never evidence of snapshot completeness, loaded EX5 or absence of orders.
"""
from mt5_evidence import decode_snapshot, _clock_ms, LIMIT

def assess(raw: bytes, limit: int = LIMIT) -> str:
    try:
        if not isinstance(raw, bytes) or not raw or len(raw) > limit:
            return "STRUCTURAL_UNAVAILABLE"
        text = decode_snapshot(raw, limit)
        if not text or not text.endswith(("\n", "\r")):
            return "STRUCTURAL_UNAVAILABLE"
        previous = None
        count = 0
        for line in text.splitlines():
            fields = line.split("\t")
            if len(fields) != 5 or not fields[3] or not fields[4]:
                return "STRUCTURAL_UNAVAILABLE"
            clock = _clock_ms(fields[2])
            if clock is None or (previous is not None and clock < previous):
                return "STRUCTURAL_UNAVAILABLE"
            previous = clock
            count += 1
        return "STRUCTURAL_CANDIDATE" if count else "STRUCTURAL_UNAVAILABLE"
    except (UnicodeError, ValueError, TypeError):
        return "STRUCTURAL_UNAVAILABLE"

def assess_pair(experts: bytes, journal: bytes, limit: int = LIMIT) -> dict:
    result = "STRUCTURAL_UNAVAILABLE"
    if (isinstance(experts, bytes) and isinstance(journal, bytes)
            and len(experts) + len(journal) <= limit
            and assess(experts, limit) == "STRUCTURAL_CANDIDATE"
            and assess(journal, limit - len(experts)) == "STRUCTURAL_CANDIDATE"):
        result = "STRUCTURAL_CANDIDATE"
    return {"snapshot_structure": result,
            "snapshot_completeness": "UNVERIFIED",
            "no_trade_proof": "NOT_ESTABLISHED"}
