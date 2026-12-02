"""Causal UTC aggregation for continuous markets with fixed-duration bars."""

from dataclasses import dataclass, replace
from datetime import datetime, timedelta
from enum import StrEnum
from uuid import NAMESPACE_URL, uuid5

from aql.contracts import Bar, ContractError, utc_time
from aql.research import MarketSnapshot


class BucketStatus(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    GAP = "gap"
    MIXED_VOLUME_UNITS = "mixed_volume_units"


@dataclass(frozen=True)
class AggregateBucket:
    start: datetime
    end: datetime
    status: BucketStatus
    child_versions: tuple[str, ...]
    bar: Bar | None = None
    version_id: str | None = None


def aggregate_bars(
    snapshot: MarketSnapshot, *, child_seconds: int, target_seconds: int, origin: datetime
) -> tuple[AggregateBucket, ...]:
    """Report buckets with observed children, using the snapshot as the calculation time."""
    utc_time(origin)
    if (
        type(child_seconds) is not int
        or type(target_seconds) is not int
        or not 0 < child_seconds < target_seconds <= 86_400
        or target_seconds % child_seconds
    ):
        raise ContractError("target must be a larger multiple of child seconds, at most one day")

    child_step = timedelta(seconds=child_seconds)
    target_step = timedelta(seconds=target_seconds)
    groups: dict[datetime, list[tuple[Bar, str]]] = {}
    for bar, version in zip(snapshot.bars, snapshot.version_ids, strict=True):
        if bar.timeframe_seconds != child_seconds:
            continue
        offset = bar.event_time - origin
        if offset % child_step:
            raise ContractError("child bar is not aligned to the configured UTC origin")
        start = origin + (offset // target_step) * target_step
        groups.setdefault(start, []).append((bar, version))

    results = []
    expected_count = target_seconds // child_seconds
    for start, rows in sorted(groups.items()):
        end = start + target_step
        rows.sort(key=lambda row: row[0].event_time)
        bars, versions = zip(*rows, strict=True)
        if end > snapshot.cutoff:
            results.append(AggregateBucket(start, end, BucketStatus.PARTIAL, versions))
            continue
        if len(bars) != expected_count:
            results.append(AggregateBucket(start, end, BucketStatus.GAP, versions))
            continue
        units = {bar.volume_unit for bar in bars}
        if len(units) != 1:
            results.append(AggregateBucket(start, end, BucketStatus.MIXED_VOLUME_UNITS, versions))
            continue
        available_at = snapshot.as_of
        bar = replace(
            bars[0],
            timeframe_seconds=target_seconds,
            event_time=start,
            available_at=available_at,
            open=bars[0].open,
            high=max(item.high for item in bars),
            low=min(item.low for item in bars),
            close=bars[-1].close,
            volume=sum(item.volume for item in bars),
            source=f"{bars[0].source}:utc-aggregate:{child_seconds}:{origin.isoformat()}",
            ingested_at=(
                available_at if snapshot.knowledge == "observed" else None
            ),
            record_created_at=None,
        )
        identity = ("utc-aggregate/v1", bar.source, bar.key, available_at.isoformat(), versions)
        version_id = str(uuid5(NAMESPACE_URL, repr(identity)))
        results.append(
            AggregateBucket(start, end, BucketStatus.COMPLETE, versions, bar, version_id)
        )
    return tuple(results)
