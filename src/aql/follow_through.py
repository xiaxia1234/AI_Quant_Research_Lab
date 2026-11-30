"""Price follow-through evidence after a frozen range reentry."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

from aql.contracts import ContractError
from aql.reentries import RangeReentry, ReentryKind, detect_range_reentries
from aql.research import MarketSnapshot

RULE_VERSION = "reentry-close-follow-through/v1"


class FollowThroughStatus(StrEnum):
    PENDING = "pending"
    SUPPORTED = "supported"
    INVALIDATED = "invalidated"
    NO_FOLLOW_THROUGH = "no_follow_through"


@dataclass(frozen=True)
class FollowThrough:
    reentry: RangeReentry
    status: FollowThroughStatus
    horizon: int
    reason: str
    available_at: datetime
    followup_versions: tuple[str, ...]
    rule_version: str = RULE_VERSION


def detect_follow_through(
    formation: MarketSnapshot,
    observation: MarketSnapshot,
    *,
    left: int,
    right: int,
    horizon: int,
) -> tuple[FollowThrough, ...]:
    """Stop at the first decisive close within a consecutive follow-up window.

    A close beyond the reentry bar's opposite extreme supports continuation.
    A close outside the originally breached boundary invalidates the reentry.
    """
    if type(horizon) is not int or horizon < 1:
        raise ContractError("follow-through horizon must be a positive integer")
    candidates = detect_range_reentries(formation, observation, left=left, right=right)
    rows = {
        (bar.timeframe_seconds, bar.event_time): (bar, version)
        for bar, version in zip(observation.bars, observation.version_ids, strict=True)
    }
    results = []
    for item in candidates:
        timeframe = item.range.timeframe_seconds
        reentry_bar, _ = rows[timeframe, item.occurrence_start]
        upward = item.kind == ReentryKind.BELOW_RANGE
        step = timedelta(seconds=timeframe)
        evidence = []
        status = FollowThroughStatus.NO_FOLLOW_THROUGH
        reason = "window_completed_without_decisive_close"
        start = item.occurrence_end
        for _ in range(horizon):
            row = rows.get((timeframe, start))
            if row is None:
                status = FollowThroughStatus.PENDING
                reason = "next_consecutive_bar_unavailable"
                break
            bar, version = row
            evidence.append(version)
            broken = bar.close < item.range.lower if upward else bar.close > item.range.upper
            supported = bar.close > reentry_bar.high if upward else bar.close < reentry_bar.low
            if broken:
                status = FollowThroughStatus.INVALIDATED
                reason = "close_outside_original_breached_boundary"
                break
            if supported:
                status = FollowThroughStatus.SUPPORTED
                reason = "close_beyond_opposite_reentry_extreme"
                break
            start += step
        results.append(FollowThrough(
            item, status, horizon, reason, observation.as_of, tuple(evidence),
        ))
    return tuple(results)
