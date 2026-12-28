"""Synthetic H1 closed-bar research baseline; never authorizes orders.

Prices and PnL are price differences per conceptual one-unit position, not
account-currency PnL, lot sizing or brokerage execution evidence.
"""
from dataclasses import dataclass
from decimal import Decimal as D, DecimalException, localcontext


class BaselineInputError(ValueError):
    pass


@dataclass(frozen=True)
class Bar:
    time: int  # opening epoch second; hourly aligned, gaps permitted
    open: D
    high: D
    low: D
    close: D


@dataclass(frozen=True)
class Observation:
    time: int
    direction: int
    gross: D
    net: D


@dataclass(frozen=True)
class Summary:
    trades: tuple[Observation, ...]
    trade_count: int
    gross_total: D
    net_total: D
    expectancy: D | None
    profit_factor: D | None
    wins: int
    losses: int
    flats: int

    @property
    def order_authorized(self) -> bool:
        return False


def _valid_prices(bar):
    values = (bar.open, bar.high, bar.low, bar.close)
    return (all(type(x) is D and x.is_finite() and x > 0 for x in values)
            and bar.high >= max(bar.open, bar.close)
            and bar.low <= min(bar.open, bar.close))


def _validate(bars, cost):
    if not isinstance(bars, tuple):
        raise BaselineInputError("bar sequence must be immutable tuple")
    if type(cost) is not D or not cost.is_finite() or cost < 0:
        raise BaselineInputError("invalid price-unit roundtrip cost")
    prior = None
    for bar in bars:
        if (not isinstance(bar, Bar) or type(bar.time) is not int
                or bar.time < 0 or bar.time % 3600 != 0
                or (prior is not None and bar.time <= prior)
                or not _valid_prices(bar)):
            raise BaselineInputError("invalid closed H1 OHLC/time")
        prior = bar.time


def simulate(bars: tuple[Bar, ...], roundtrip_cost_price: D) -> Summary:
    """Reference: closed i-2/i-1 signals, hypothetical i / i+1 opens."""
    _validate(bars, roundtrip_cost_price)
    try:
        with localcontext() as ctx:
            ctx.prec = 50
            trades = []
            for i in range(2, len(bars) - 1):
                prior, recent = bars[i - 2].close, bars[i - 1].close
                direction = (recent > prior) - (recent < prior)
                if direction == 0:
                    continue
                gross = (bars[i + 1].open - bars[i].open) * direction
                net = gross - roundtrip_cost_price
                trades.append(Observation(bars[i].time, direction, gross, net))
            records = tuple(trades)
            total_gross = sum((x.gross for x in records), D(0))
            total_net = sum((x.net for x in records), D(0))
            count = len(records)
            positive = sum((x.net for x in records if x.net > 0), D(0))
            negative = sum((x.net for x in records if x.net < 0), D(0))
            pf = positive / -negative if negative < 0 else None
            return Summary(records, count, total_gross, total_net,
                           total_net / count if count else None, pf,
                           sum(x.net > 0 for x in records),
                           sum(x.net < 0 for x in records),
                           sum(x.net == 0 for x in records))
    except (ArithmeticError, DecimalException, OverflowError) as exc:
        raise BaselineInputError("nonrepresentable result") from exc
