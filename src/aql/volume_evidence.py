"""Compare a range reentry bar's volume with a point-in-time baseline."""

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal, localcontext
from enum import StrEnum

from aql.contracts import ContractError
from aql.reentries import RangeReentry, detect_range_reentries
from aql.research import MarketSnapshot

RULE_VERSION = "prior-contiguous-volume-median/v1"


class VolumeStatus(StrEnum):
    AVAILABLE = "available"
    MISSING_BASELINE = "missing_baseline"
    LATE_BASELINE = "late_baseline"
    MIXED_UNIT = "mixed_unit"
    CHANGED_VERSION = "changed_version"
    ZERO_BASELINE = "zero_baseline"


@dataclass(frozen=True)
class ReentryVolume:
    reentry: RangeReentry
    status: VolumeStatus
    lookback: int
    volume: Decimal
    volume_unit: str
    baseline_median: Decimal | None = None
    ratio: Decimal | None = None
    baseline_versions: tuple[str, ...] = ()
    rule_version: str = RULE_VERSION


def detect_reentry_volume(
    formation: MarketSnapshot,
    observation: MarketSnapshot,
    *,
    left: int,
    right: int,
    lookback: int,
) -> tuple[ReentryVolume, ...]:
    """Attach diagnostics using only prior bars already known at reentry-bar open."""
    if type(lookback) is not int or lookback < 1:
        raise ContractError("volume lookback must be a positive integer")
    candidates = detect_range_reentries(formation, observation, left=left, right=right)
    before = {
        (bar.timeframe_seconds, bar.event_time): (bar, version)
        for bar, version in zip(formation.bars, formation.version_ids, strict=True)
    }
    after = {
        (bar.timeframe_seconds, bar.event_time): (bar, version)
        for bar, version in zip(observation.bars, observation.version_ids, strict=True)
    }

    def evaluate(candidate: RangeReentry) -> ReentryVolume:
        timeframe = candidate.range.timeframe_seconds
        start = candidate.occurrence_start
        bar, _ = after[timeframe, start]
        base = (candidate, lookback, bar.volume, bar.volume_unit)
        values = []
        versions = []
        step = timedelta(seconds=timeframe)
        if lookback > len(before) + len(after):
            return ReentryVolume(base[0], VolumeStatus.MISSING_BASELINE, *base[1:])
        for offset in range(1, lookback + 1):
            key = (timeframe, start - step * offset)
            old, new = before.get(key), after.get(key)
            row = new or old
            if row is None:
                status = VolumeStatus.MISSING_BASELINE
            elif old is not None and new is not None and old != new:
                status = VolumeStatus.CHANGED_VERSION
            else:
                prior, version = row
                known_at = max(prior.available_at, prior.ingested_at or prior.available_at)
                if known_at > start:
                    status = VolumeStatus.LATE_BASELINE
                elif prior.volume_unit != bar.volume_unit:
                    status = VolumeStatus.MIXED_UNIT
                else:
                    values.append(prior.volume)
                    versions.append(version)
                    continue
            return ReentryVolume(base[0], status, *base[1:])

        values.sort()
        mid = len(values) // 2
        with localcontext() as context:
            context.prec = 34
            median = values[mid] if len(values) % 2 else (values[mid - 1] + values[mid]) / 2
            status = VolumeStatus.AVAILABLE if median else VolumeStatus.ZERO_BASELINE
            ratio = bar.volume / median if median else None
        return ReentryVolume(base[0], status, *base[1:], median, ratio, tuple(reversed(versions)))

    return tuple(evaluate(candidate) for candidate in candidates)
