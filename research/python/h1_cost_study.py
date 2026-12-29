"""Fixed-scenario H1 research report on privately held CSV, no order routing.

The 70/30 chronology is a post-hoc diagnostic, NOT an independent locked OOS.
"""
from decimal import Decimal as D, localcontext, DecimalException

from h1_baseline import BaselineInputError, simulate
from h1_csv_research import load_h1_csv, ResearchInputError

COST_GRID = (D("0"), D("0.00005"), D("0.00010"), D("0.00020"),
             D("0.00030"))


class StudyInputError(ValueError):
    pass


def _metrics(observations, cost):
    """No signal recomputation, only subtract a scenario cost per observation."""
    n = len(observations)
    net = [o.gross - cost for o in observations]
    total = sum(net, D(0))
    gain = sum((v for v in net if v > 0), D(0))
    loss = sum((v for v in net if v < 0), D(0))
    return {
        "trade_count": n,
        "net_total_price": str(total),
        "expectancy_price": str(total / n) if n else None,
        "profit_factor": str(gain / -loss) if loss < 0 else None,
        "wins": sum(v > 0 for v in net),
        "losses": sum(v < 0 for v in net),
        "flats": sum(v == 0 for v in net),
    }


def analyze_costs(raw: bytes, *, asof_utc: str, broker: str,
                  symbol: str, capture_method: str) -> dict:
    # These declarations are not authenticated source provenance.
    if any(type(x) is not str or not x.strip() or len(x) > 160
           for x in (broker, symbol, capture_method)):
        raise StudyInputError("invalid source declaration")
    try:
        bars, gaps = load_h1_csv(raw, asof_utc=asof_utc)
        # Fixed signals are created once, before computing any cost scenario.
        baseline = simulate(bars, D(0))
        observations = baseline.trades
        boundary = (len(observations) * 7) // 10
        with localcontext() as ctx:
            ctx.prec = 50
            scenarios = tuple({
                "cost_price": str(cost),
                "whole": _metrics(observations, cost),
                "development": _metrics(observations[:boundary], cost),
                "holdout_diagnostic": _metrics(observations[boundary:], cost),
            } for cost in COST_GRID)
    except (ResearchInputError, BaselineInputError, DecimalException,
            OverflowError, ArithmeticError) as exc:
        raise StudyInputError("invalid H1 input or scenario arithmetic") from exc
    return {
        "schema_version": 1,
        "bar_count": len(bars),
        "missing_hour_slots": gaps,
        "holdout_class": "NOT_INDEPENDENT_OOS",
        "scenarios": scenarios,
        "data_provenance": "DECLARED_UNVERIFIED",
        "snapshot_completeness": "UNVERIFIED",
        "order_authorized": False,
        "release_gate": "INCONCLUSIVE",
    }
