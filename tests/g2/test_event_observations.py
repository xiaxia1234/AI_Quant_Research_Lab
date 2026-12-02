from dataclasses import replace
from decimal import Decimal

from aql.event_observations import Hypothesis, observe_reentry_events
from aql.follow_through import FollowThroughStatus
from aql.research import Certainty, EventLifecycle
from aql.volume_evidence import VolumeStatus

from .test_pivots import bar, snapshot
from .test_reentries import formation


def observe(*rows, minute, lookback=1):
    return observe_reentry_events(
        formation(), snapshot(*rows, minute=minute), left=1, right=1,
        volume_lookback=lookback, followup_horizon=2,
    )


def test_spring_keeps_supporting_price_and_volume_without_validation():
    event = replace(bar(5, 5, low="0.4"), volume=Decimal("3"))
    later = replace(bar(6, 7), close=Decimal("6"))
    (result,) = observe(event, later, minute=7)
    assert result.hypothesis == Hypothesis.SPRING
    assert result.lifecycle == EventLifecycle.CANDIDATE
    assert result.certainty == Certainty.UNRESOLVED
    assert result.volume.ratio == Decimal("3")
    assert result.follow_through.status == FollowThroughStatus.SUPPORTED
    assert result.volume.reentry == result.follow_through.reentry


def test_utad_retains_counterevidence_on_invalidation():
    failure = replace(bar(6, 10), close=Decimal("9"))
    (result,) = observe(bar(5, 9), failure, minute=7)
    assert result.hypothesis == Hypothesis.UTAD
    assert result.lifecycle == EventLifecycle.INVALIDATED
    assert result.follow_through.followup_versions


def test_missing_volume_keeps_candidate_and_no_breach_produces_no_event():
    (result,) = observe(bar(5, 9), minute=6, lookback=6)
    assert result.volume.status == VolumeStatus.MISSING_BASELINE
    assert result.lifecycle == EventLifecycle.CANDIDATE
    assert result.follow_through.status == FollowThroughStatus.PENDING
    assert observe(bar(5, 5), minute=6) == ()
