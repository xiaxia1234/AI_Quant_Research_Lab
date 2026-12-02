"""Neutral range candidates from confirmed pivots, grouped by timeframe."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal

from aql.pivots import Direction, Pivot, detect_pivots
from aql.research import MarketSnapshot, SwingStatus

RULE_VERSION = "latest-opposite-pivots/v1"


@dataclass(frozen=True)
class RangeCandidate:
    snapshot_id: str
    timeframe_seconds: int
    lower: Decimal
    upper: Decimal
    start: datetime
    end: datetime
    available_at: datetime
    high_pivot_version: str
    low_pivot_version: str
    evidence_versions: tuple[str, ...]
    rule_version: str = RULE_VERSION


def detect_range_candidates(
    snapshot: MarketSnapshot, *, left: int, right: int
) -> tuple[RangeCandidate, ...]:
    """Return at most one candidate per timeframe at the snapshot's as-of time.

    Use the latest confirmed anchor and its nearest earlier opposite anchor.
    An ambiguous dual pivot or a gap between the anchors blocks the candidate.
    """
    scan = detect_pivots(snapshot, left=left, right=right)
    confirmed: dict[int, dict[datetime, list[Pivot]]] = {}
    for pivot in scan.transitions:
        if pivot.status == SwingStatus.CONFIRMED:
            anchors = confirmed.setdefault(pivot.timeframe_seconds, {})
            anchors.setdefault(pivot.occurrence_start, []).append(pivot)

    series = {}
    for bar, version in zip(snapshot.bars, snapshot.version_ids, strict=True):
        series.setdefault(bar.timeframe_seconds, {})[bar.event_time] = (bar, version)

    candidates = []
    for timeframe, anchors in sorted(confirmed.items()):
        latest_time = max(anchors)
        if len(anchors[latest_time]) != 1:
            continue
        latest = anchors[latest_time][0]
        earlier = None
        for stamp in sorted(anchors, reverse=True)[1:]:
            group = anchors[stamp]
            if len(group) != 1:
                break
            if group[0].direction != latest.direction:
                earlier = group[0]
                break
        if earlier is None:
            continue
        high, low = (latest, earlier) if latest.direction == Direction.HIGH else (earlier, latest)
        if high.price <= low.price:
            continue

        step = timedelta(seconds=timeframe)
        span = latest_time - earlier.occurrence_start
        if span % step:
            continue
        count = span // step + 1
        bars = series[timeframe]
        if count > len(bars):
            continue
        rows = [bars.get(earlier.occurrence_start + step * index) for index in range(count)]
        if any(row is None for row in rows):
            continue
        interval = [row for row in rows if row is not None]
        if any(bar.high > high.price or bar.low < low.price for bar, _ in interval):
            continue

        available = max(
            high.available_at,
            low.available_at,
            *(max(bar.available_at, bar.ingested_at or bar.available_at) for bar, _ in interval),
        )
        versions = dict.fromkeys((
            *earlier.evidence_versions, *(version for _, version in interval),
            *latest.evidence_versions,
        ))
        candidates.append(RangeCandidate(
            snapshot.snapshot_id, timeframe, low.price, high.price,
            earlier.occurrence_start, latest.occurrence_end, available,
            high.version_id, low.version_id, tuple(versions),
        ))
    return tuple(candidates)
