"""Offline confirmed pivot primitive; caller supplies closed immutable bars."""
from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

@dataclass(frozen=True)
class Bar:
    time: int
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal

@dataclass(frozen=True)
class Pivot:
    kind: str
    center_time: int
    confirmation_time: int
    price: Decimal

def confirmed_pivots(bars: Iterable[Bar], left: int, right: int) -> tuple[Pivot, ...]:
    """Return pivots in confirmation order; available only after confirmation close."""
    if type(left) is not int or type(right) is not int or min(left,right)<1:
        raise ValueError("positive integer windows required")
    data=tuple(bars)
    previous=0
    for bar in data:
        if not isinstance(bar,Bar) or type(bar.time) is not int or bar.time<=previous:
            raise ValueError("strictly increasing positive integer timestamps required")
        prices=(bar.open,bar.high,bar.low,bar.close)
        if any(not isinstance(p,Decimal) or not p.is_finite() or p<=0 for p in prices):
            raise ValueError("finite positive Decimal prices required")
        if not (bar.low<=min(bar.open,bar.close)<=max(bar.open,bar.close)<=bar.high):
            raise ValueError("invalid OHLC geometry")
        previous=bar.time
    result=[]
    for i in range(left,len(data)-right):
        center=data[i]
        neighbors=data[i-left:i]+data[i+1:i+right+1]
        confirmation=data[i+right].time
        if all(center.high>b.high for b in neighbors):
            result.append(Pivot("HIGH",center.time,confirmation,center.high))
        if all(center.low<b.low for b in neighbors):
            result.append(Pivot("LOW",center.time,confirmation,center.low))
    return tuple(result)


@dataclass(frozen=True)
class ClassifiedPivot:
    pivot: Pivot
    label: str

def classify_structure(bars: Iterable[Bar], left: int, right: int) -> tuple[ClassifiedPivot, ...]:
    """Compare confirmed pivots with the previous pivot of the same kind."""
    previous: dict[str, Decimal] = {}
    result = []
    for pivot in confirmed_pivots(bars, left, right):
        prior = previous.get(pivot.kind)
        if prior is None:
            label = "FIRST_HIGH" if pivot.kind == "HIGH" else "FIRST_LOW"
        elif pivot.kind == "HIGH":
            label = "HH" if pivot.price > prior else "LH" if pivot.price < prior else "EH"
        else:
            label = "HL" if pivot.price > prior else "LL" if pivot.price < prior else "EL"
        result.append(ClassifiedPivot(pivot, label))
        previous[pivot.kind] = pivot.price
    return tuple(result)


@dataclass(frozen=True)
class StructureBreak:
    direction: str
    reference: Pivot
    event_time: int

def _eligible_break(close: Decimal, high: Pivot | None, low: Pivot | None) -> Pivot | None:
    if high is not None and low is not None and high.price <= low.price:
        return None
    if high is not None and close > high.price:
        return high
    if low is not None and close < low.price:
        return low
    return None

def detect_structure_breaks(bars: Iterable[Bar], left: int, right: int) -> tuple[StructureBreak, ...]:
    """Detect strict close breaks of previously confirmed, unconsumed levels."""
    data = tuple(bars)
    pivots = confirmed_pivots(data, left, right)
    by_time: dict[int, list[Pivot]] = {}
    for pivot in pivots:
        by_time.setdefault(pivot.confirmation_time, []).append(pivot)
    active: dict[str, Pivot] = {}
    result = []
    for bar in data:
        reference = _eligible_break(bar.close, active.get("HIGH"), active.get("LOW"))
        if reference is not None:
            result.append(StructureBreak("UP" if reference.kind == "HIGH" else "DOWN",
                                         reference, bar.time))
            del active[reference.kind]
        for pivot in by_time.get(bar.time, ()):
            active[pivot.kind] = pivot
    return tuple(result)
