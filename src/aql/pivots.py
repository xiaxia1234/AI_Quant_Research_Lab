"""Strict local swing pivots over an immutable market snapshot.

Timestamps describe deterministic logical replay, not wall-clock processing.
Each timeframe is scanned separately. Gaps stop the right window.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from uuid import NAMESPACE_URL, uuid5

from aql.contracts import Bar, ContractError
from aql.research import MarketSnapshot, SwingStatus

RULE_VERSION = "strict-unique-window/v1"


class Direction(StrEnum):
    HIGH = "high"
    LOW = "low"


@dataclass(frozen=True)
class Pivot:
    pivot_id: str
    version_id: str
    direction: Direction
    price: Decimal
    timeframe_seconds: int
    occurrence_start: datetime
    occurrence_end: datetime
    status: SwingStatus
    knowledge_time: datetime
    decision_time: datetime
    available_at: datetime
    evidence_versions: tuple[str, ...]
    anchor_version: str
    reason: str


@dataclass(frozen=True)
class PivotScan:
    snapshot_id: str
    left: int
    right: int
    rule_version: str
    knowledge: str
    transitions: tuple[Pivot, ...]


def _known(bar: Bar) -> datetime:
    return max(bar.available_at, bar.ingested_at or bar.available_at)


def detect_pivots(snapshot: MarketSnapshot, *, left: int, right: int) -> PivotScan:
    """Emit candidate and terminal versions with their respective replay times.

    Missing right bars leave the candidate pending. Same-bar high and low
    candidates are independent and carry no implied intrabar ordering.
    """
    if type(left) is not int or type(right) is not int or min(left, right) < 1:
        raise ContractError("pivot windows must be positive integer bar counts")

    series: dict[int, dict[datetime, tuple[Bar, str]]] = {}
    for bar, version in zip(snapshot.bars, snapshot.version_ids, strict=True):
        series.setdefault(bar.timeframe_seconds, {})[bar.event_time] = (bar, version)

    transitions = []
    for timeframe, by_time in sorted(series.items()):
        step = timedelta(seconds=timeframe)
        for start, (anchor, anchor_version) in sorted(by_time.items()):
            left_rows = [by_time.get(start - step * i) for i in range(left, 0, -1)]
            if any(row is None for row in left_rows):
                continue
            window = tuple(row for row in left_rows if row is not None)
            for direction in Direction:
                transitions.extend(
                    _replay(by_time, anchor, anchor_version, window, direction, left, right)
                )

    transitions.sort(key=lambda pivot: (
        pivot.decision_time, pivot.pivot_id, pivot.status != SwingStatus.CANDIDATE,
    ))
    return PivotScan(
        snapshot.snapshot_id, left, right, RULE_VERSION, snapshot.knowledge, tuple(transitions)
    )


def _replay(by_time, anchor, anchor_version, left_rows, direction, left, right):
    step = timedelta(seconds=anchor.timeframe_seconds)
    start = anchor.event_time
    price = getattr(anchor, direction.value)

    def strict_extreme(bar: Bar) -> bool:
        other = getattr(bar, direction.value)
        return price > other if direction == Direction.HIGH else price < other

    if not all(strict_extreme(bar) for bar, _ in left_rows):
        return ()
    pivot_id = str(uuid5(NAMESPACE_URL, repr((
        RULE_VERSION, anchor.venue, anchor.symbol, anchor.source, anchor.timeframe_seconds,
        start.isoformat(), direction.value, left, right,
    ))))
    evidence = [*left_rows, (anchor, anchor_version)]

    def emit(status: SwingStatus, reason: str) -> Pivot:
        stamp = max(_known(bar) for bar, _ in evidence)
        versions = tuple(version for _, version in evidence)
        version_id = str(uuid5(NAMESPACE_URL, repr((pivot_id, status.value, versions))))
        return Pivot(
            pivot_id, version_id, direction, price, anchor.timeframe_seconds, start, start + step,
            status, stamp, stamp, stamp, versions, anchor_version, reason,
        )

    candidate = emit(SwingStatus.CANDIDATE, "strict_left_extreme")
    for offset in range(1, right + 1):
        row = by_time.get(start + step * offset)
        if row is None:
            return (candidate,)
        evidence.append(row)
        if not strict_extreme(row[0]):
            return candidate, emit(SwingStatus.INVALIDATED, "right_equal_or_more_extreme")
    return candidate, emit(SwingStatus.CONFIRMED, "complete_strict_right_window")
