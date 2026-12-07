"""Offline reference only. No broker API and no order authorization."""
from dataclasses import dataclass
from decimal import Decimal as D, DecimalException, localcontext

@dataclass(frozen=True)
class Limits:
    trade: D
    portfolio: D
    peak_drawdown: D
    daily_loss: D
    weekly_loss: D

@dataclass(frozen=True)
class Snapshot:
    equity: D
    peak: D
    daily_base: D
    weekly_base: D
    open_loss: D
    pending_loss: D
    inflight_loss: D
    complete: bool
    locked: bool

@dataclass(frozen=True)
class Decision:
    within_budget: bool
    locked: bool
    reason: str

    @property
    def order_authorized(self):
        return False

def valid_number(x):
    return isinstance(x,D) and x.is_finite()

def evaluate(snapshot, limits, candidate):
    if not isinstance(snapshot,Snapshot) or not isinstance(limits,Limits):
        return Decision(False,True,"invalid_input")
    if type(snapshot.locked) is not bool or type(snapshot.complete) is not bool:
        return Decision(False,True,"invalid_flags")
    if snapshot.locked:
        return Decision(False,True,"latched")
    if not snapshot.complete:
        return Decision(False,True,"incomplete_snapshot")
    ratios=(limits.trade,limits.portfolio,limits.peak_drawdown,limits.daily_loss,limits.weekly_loss)
    if any(not valid_number(x) or not D(0)<x<=D(1) for x in ratios):
        return Decision(False,True,"invalid_policy")
    bases=(snapshot.equity,snapshot.peak,snapshot.daily_base,snapshot.weekly_base)
    if any(not valid_number(x) or x<=0 for x in bases) or snapshot.peak<snapshot.equity:
        return Decision(False,True,"invalid_baseline")
    losses=(snapshot.open_loss,snapshot.pending_loss,snapshot.inflight_loss)
    if any(not valid_number(x) or x<0 for x in losses):
        return Decision(False,True,"invalid_inventory")
    try:
        with localcontext() as ctx:
            ctx.prec=50
            for base,ratio,reason in ((snapshot.peak,limits.peak_drawdown,"peak_drawdown"),
                                      (snapshot.daily_base,limits.daily_loss,"daily_loss"),
                                      (snapshot.weekly_base,limits.weekly_loss,"weekly_loss")):
                if base-snapshot.equity>=base*ratio:
                    return Decision(False,True,reason)
            if not valid_number(candidate) or candidate<=0:
                return Decision(False,False,"invalid_candidate")
            if candidate>snapshot.equity*limits.trade:
                return Decision(False,False,"trade_limit")
            if sum(losses,D(0))+candidate>snapshot.equity*limits.portfolio:
                return Decision(False,False,"portfolio_limit")
            return Decision(True,False,"within_budget")
    except DecimalException:
        return Decision(False,True,"arithmetic_failure")
