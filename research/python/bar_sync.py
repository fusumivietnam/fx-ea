"""Independent reference model for latest-only closed-bar observation."""
def aligned_bar(bars, valid):
    if not bars or len(bars) != len(valid):
        return None
    if not all(valid) or bars[0] <= 0 or any(b != bars[0] for b in bars):
        return None
    return bars[0]

def new_event(previous, current):
    """Return whether to emit a strictly newer observation."""
    if current <= previous or current <= 0:
        return False
    return True
