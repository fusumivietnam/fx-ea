"""Read-only single-tick broker spread diagnostic; NOT historic execution cost.

No account calls, orders, account IDs, server details or raw bid/ask output.
"""
import argparse
from decimal import Decimal as D, InvalidOperation, localcontext
import json
import math
import sys
import time


class CostInputError(ValueError):
    pass


def _number(value):
    if isinstance(value, bool) or not isinstance(value, (int, float, D)):
        raise CostInputError("invalid numeric metadata")
    if isinstance(value, float) and not math.isfinite(value):
        raise CostInputError("nonfinite market quote")
    try:
        result = D(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise CostInputError("invalid price representation") from exc
    if not result.is_finite():
        raise CostInputError("nonfinite market quote")
    return result


def analyze_snapshot(info, tick, *, now_epoch: int,
                     pip_size: D, max_age_seconds: int = 300) -> dict:
    """Redacted, price-unit snapshot; no historical or total-cost assertion."""
    if (type(now_epoch) is not int or now_epoch < 0
            or type(max_age_seconds) is not int or max_age_seconds <= 0
            or type(pip_size) is not D or not pip_size.is_finite()
            or pip_size <= 0 or info is None or tick is None):
        raise CostInputError("invalid probe parameters")
    try:
        point = _number(info.point)
        digits = info.digits
        meta_spread = _number(info.spread)
        bid = _number(tick.bid)
        ask = _number(tick.ask)
        tick_epoch = tick.time
    except (AttributeError, ValueError, TypeError, OverflowError) as exc:
        raise CostInputError("missing market metadata") from exc
    if (point <= 0 or meta_spread < 0 or bid <= 0 or ask < bid
            or type(digits) is not int or not 0 <= digits <= 10
            or type(tick_epoch) is not int or tick_epoch <= 0
            or tick_epoch > now_epoch):
        raise CostInputError("invalid or future market tick")
    stale = now_epoch - tick_epoch > max_age_seconds
    with localcontext() as ctx:
        ctx.prec = 50
        raw_spread = ask - bid
        return {
            "schema_version": 1,
            "quote_status": "STALE" if stale else "FRESH_SNAPSHOT_ONLY",
            "spread_price": None if stale else str(raw_spread),
            "spread_pips": None if stale else str(raw_spread / pip_size),
            "metadata_spread_pips": None if stale else str(
                meta_spread * point / pip_size),
            "historical_cost": "UNVERIFIED",
            "cost_authority": "UNVERIFIED",
            "order_authorized": False,
            "release_gate": "INCONCLUSIVE",
        }


def inspect_terminal(mt5, *, symbol: str, now_epoch: int,
                     pip_size: D, max_age_seconds: int = 300) -> dict:
    if (type(symbol) is not str or not 1 <= len(symbol) <= 64
            or not all(c.isascii() and (c.isalnum() or c in "._-")
                       for c in symbol)):
        raise CostInputError("invalid symbol")
    try:
        initialized = mt5.initialize()
    except Exception as exc:
        raise CostInputError("terminal init failed") from exc
    if not initialized:
        raise CostInputError("terminal unavailable")
    try:
        info = mt5.symbol_info(symbol)
        tick = mt5.symbol_info_tick(symbol)
        return analyze_snapshot(info, tick, now_epoch=now_epoch,
                                pip_size=pip_size,
                                max_age_seconds=max_age_seconds)
    except Exception as exc:
        raise CostInputError("market snapshot unavailable") from exc
    finally:
        mt5.shutdown()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Private MT5 single-tick spread observation; no order API")
    parser.add_argument("--symbol", required=True)
    parser.add_argument("--pip-size", required=True)
    args = parser.parse_args(argv)
    try:
        import MetaTrader5 as mt5
        pip_size = D(args.pip_size)
        result = inspect_terminal(mt5, symbol=args.symbol,
                                  now_epoch=int(time.time()),
                                  pip_size=pip_size)
    except (ImportError, ValueError, TypeError, ArithmeticError, OSError):
        print("REJECTED: read-only broker spread probe unavailable.",
              file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
