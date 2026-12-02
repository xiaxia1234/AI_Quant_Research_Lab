"""Combine range reentry measurements into provisional Wyckoff observations."""

from dataclasses import dataclass
from enum import StrEnum

from aql.follow_through import FollowThrough, FollowThroughStatus, detect_follow_through
from aql.reentries import ReentryKind
from aql.research import Certainty, EventLifecycle, MarketSnapshot
from aql.volume_evidence import ReentryVolume, detect_reentry_volume


class Hypothesis(StrEnum):
    SPRING = "spring"
    UTAD = "utad"


@dataclass(frozen=True)
class ReentryObservation:
    hypothesis: Hypothesis
    lifecycle: EventLifecycle
    certainty: Certainty
    volume: ReentryVolume
    follow_through: FollowThrough


def observe_reentry_events(
    formation: MarketSnapshot,
    observation: MarketSnapshot,
    *,
    left: int,
    right: int,
    volume_lookback: int,
    followup_horizon: int,
) -> tuple[ReentryObservation, ...]:
    """Report evidence and counterevidence for review without inferring market phase."""
    volumes = detect_reentry_volume(
        formation, observation, left=left, right=right, lookback=volume_lookback,
    )
    followups = detect_follow_through(
        formation, observation, left=left, right=right, horizon=followup_horizon,
    )
    followup_by_reentry = {result.reentry: result for result in followups}
    results = []
    for volume in volumes:
        follow = followup_by_reentry[volume.reentry]
        hypothesis = (
            Hypothesis.SPRING
            if volume.reentry.kind == ReentryKind.BELOW_RANGE
            else Hypothesis.UTAD
        )
        lifecycle = EventLifecycle.CANDIDATE
        if follow.status == FollowThroughStatus.INVALIDATED:
            lifecycle = EventLifecycle.INVALIDATED
        results.append(ReentryObservation(
            hypothesis, lifecycle, Certainty.UNRESOLVED, volume, follow,
        ))
    return tuple(results)
