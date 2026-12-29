"""Strict offline H1 CSV research adapter; never contacts MT5 or sends orders."""
import csv
from datetime import datetime, timezone
from decimal import Decimal as D, InvalidOperation
from io import StringIO
import re

from h1_baseline import Bar, BaselineInputError, simulate

CAP_BYTES = 32 * 1024 * 1024
MAX_ROWS = 200_000
HEADER = ("time_utc", "open", "high", "low", "close")
UTC_HOUR = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:00:00Z")


class ResearchInputError(ValueError):
    pass


def _utc_epoch(value: str) -> int:
    if not isinstance(value, str) or UTC_HOUR.fullmatch(value) is None:
        raise ResearchInputError("invalid UTC H1 time")
    try:
        when = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        return int(when.replace(tzinfo=timezone.utc).timestamp())
    except (ValueError, OverflowError, OSError) as exc:
        raise ResearchInputError("invalid UTC H1 time") from exc


def _decimal(value: str) -> D:
    if not isinstance(value, str) or not value or value.strip() != value:
        raise ResearchInputError("missing or noncanonical price")
    try:
        number = D(value)
    except InvalidOperation as exc:
        raise ResearchInputError("invalid OHLC") from exc
    if not number.is_finite() or number <= 0:
        raise ResearchInputError("nonpositive/nonfinite price")
    return number


def load_h1_csv(raw: bytes, *, asof_utc: str,
                max_rows: int = MAX_ROWS) -> tuple[tuple[Bar, ...], int]:
    """Read explicit UTC bar-opening times; do not infer broker timezone."""
    cutoff = _utc_epoch(asof_utc)
    if (type(raw) is not bytes or not raw or len(raw) > CAP_BYTES
            or type(max_rows) is not int or not 1 <= max_rows <= MAX_ROWS):
        raise ResearchInputError("invalid or oversized input")
    try:
        content = raw.decode("utf-8-sig", errors="strict")
        if not content.endswith("\n") or "\x00" in content:
            raise ResearchInputError("truncated or invalid CSV")
        reader = csv.reader(StringIO(content, newline=""), strict=True)
        if tuple(next(reader)) != HEADER:
            raise ResearchInputError("unexpected H1 CSV header")
        bars = []
        previous = None
        gaps = 0
        for row in reader:
            if len(row) != len(HEADER) or len(bars) >= max_rows:
                raise ResearchInputError("invalid H1 record count/columns")
            at = _utc_epoch(row[0])
            if at + 3600 > cutoff:
                raise ResearchInputError("unclosed bar in historical snapshot")
            if previous is not None:
                if at <= previous or (at-previous) % 3600:
                    raise ResearchInputError("nonmonotonic or non-H1 data")
                gaps += (at - previous)//3600 - 1
            bars.append(Bar(at,*(_decimal(value) for value in row[1:])))
            # Bar fields are open,high,low,close by exact CSV contract.
            prior = bars[-1]
            if prior.high < max(prior.open, prior.close) or prior.low > min(prior.open, prior.close):
                raise ResearchInputError("invalid OHLC envelope")
            previous = at
        if not bars:
            raise ResearchInputError("no historical bars")
        return tuple(bars), gaps
    except (UnicodeError, csv.Error, StopIteration, TypeError) as exc:
        raise ResearchInputError("invalid H1 CSV encoding/layout") from exc


def evaluate_csv(raw: bytes, *, asof_utc: str, broker: str, symbol: str,
                 capture_method: str, roundtrip_cost_price: D) -> dict:
    """Return redacted research metrics; declared provenance is not verified."""
    if any(not isinstance(x, str) or not x.strip() or len(x) > 160
           for x in (broker, symbol, capture_method)):
        raise ResearchInputError("source declaration required")
    if (type(roundtrip_cost_price) is not D
            or not roundtrip_cost_price.is_finite()
            or roundtrip_cost_price < 0):
        raise ResearchInputError("invalid roundtrip cost")
    bars, gaps = load_h1_csv(raw, asof_utc=asof_utc)
    try:
        result = simulate(bars, roundtrip_cost_price)
    except BaselineInputError as exc:
        raise ResearchInputError("invalid historical input") from exc
    return {
        "schema_version": 1,
        "bar_count": len(bars),
        "missing_hour_slots": gaps,
        "trade_count": result.trade_count,
        "net_total_price": str(result.net_total),
        "gross_total_price": str(result.gross_total),
        "expectancy_price": None if result.expectancy is None else str(result.expectancy),
        "profit_factor": None if result.profit_factor is None else str(result.profit_factor),
        "wins": result.wins,
        "losses": result.losses,
        "flats": result.flats,
        "data_provenance": "DECLARED_UNVERIFIED",
        "snapshot_completeness": "UNVERIFIED",
        "order_authorized": False,
        "release_gate": "INCONCLUSIVE"
    }
