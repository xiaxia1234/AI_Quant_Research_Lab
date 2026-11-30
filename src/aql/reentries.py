"""Price-only failed-breakout evidence against a previously frozen range."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from enum import StrEnum

from aql.contracts import ContractError
from aql.ranges import RangeCandidate, detect_range_candidates
from aql.research import MarketSnapshot


class ReentryKind(StrEnum):
    BELOW_RANGE = "below_range"
    ABOVE_RANGE = "above_range"


@dataclass(frozen=True)
class RangeReentry:
    kind: ReentryKind
    range: RangeCandidate
    bar_version: str
    occurrence_start: datetime
    occurrence_end: datetime
    available_at: datetime


def detect_range_reentries(
    formation: MarketSnapshot, observation: MarketSnapshot, *, left: int, right: int
) -> tuple[RangeReentry, ...]:
    """Evaluate the first boundary breach, using only consecutive follow-up bars.

    A single-sided breach with a close strictly inside is a price candidate.
    Dual breaches and closes outside terminate this frozen range evaluation.
    """
    origin, observed = formation.bars[0], observation.bars[0]
    if (
        (origin.venue, origin.symbol, origin.source)
        != (observed.venue, observed.symbol, observed.source)
        or formation.product != observation.product
        or formation.knowledge != observation.knowledge
        or formation.as_of > observation.as_of
    ):
        raise ContractError("reentry snapshots must describe the same series and knowledge policy")

    observations = {
        (bar.timeframe_seconds, bar.event_time): (bar, version)
        for bar, version in zip(observation.bars, observation.version_ids, strict=True)
    }
    results = []
    for candidate in detect_range_candidates(formation, left=left, right=right):
        timeframe = candidate.timeframe_seconds
        step = timedelta(seconds=timeframe)
        last = max(
            (bar for bar in formation.bars if bar.timeframe_seconds == timeframe),
            key=lambda bar: bar.event_time,
        )
        if not candidate.lower < last.close < candidate.upper:
            continue
        start = last.event_time + step
        # If the next interval had already opened, its intrabar timing is unknown.
        if start < formation.as_of:
            continue
        while (row := observations.get((timeframe, start))) is not None:
            bar, version = row
            below = bar.low < candidate.lower
            above = bar.high > candidate.upper
            if not below and not above:
                start += step
                continue
            if below != above and candidate.lower < bar.close < candidate.upper:
                results.append(RangeReentry(
                    ReentryKind.BELOW_RANGE if below else ReentryKind.ABOVE_RANGE,
                    candidate,
                    version,
                    start,
                    start + step,
                    max(observation.as_of, candidate.available_at),
                ))
            break
    return tuple(results)
