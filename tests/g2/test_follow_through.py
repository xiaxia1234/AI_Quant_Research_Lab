from dataclasses import replace
from decimal import Decimal

import pytest

from aql.contracts import ContractError
from aql.follow_through import FollowThroughStatus, detect_follow_through

from .test_pivots import bar, snapshot
from .test_reentries import formation


def check(*rows, minute, horizon=2):
    observed = snapshot(*rows, minute=minute)
    (result,) = detect_follow_through(
        formation(), observed, left=1, right=1, horizon=horizon,
    )
    return result, observed


def test_first_decisive_upward_close_keeps_only_its_evidence():
    candidate = bar(5, 5, low="0.4")
    support = replace(bar(6, 7), close=Decimal("6"), ingested_at=bar(8, 7).available_at)
    later = replace(bar(7, 5, low="0.2"), close=Decimal("0.3"))
    result, observed = check(candidate, support, later, minute=9)
    assert result.status == FollowThroughStatus.SUPPORTED
    assert result.followup_versions == (observed.version_ids[1],)
    assert result.available_at == observed.as_of


def test_upper_reentry_can_show_downward_follow_through():
    candidate = bar(5, 9)
    support = replace(bar(6, 5, low="0.5"), close=Decimal("0.75"))
    result, _ = check(candidate, support, minute=7)
    assert result.status == FollowThroughStatus.SUPPORTED


def test_close_back_outside_original_boundary_invalidates():
    candidate = bar(5, 9)
    failure = replace(bar(6, 10), close=Decimal("9"))
    result, _ = check(candidate, failure, minute=7)
    assert result.status == FollowThroughStatus.INVALIDATED


def test_gap_cannot_be_skipped_and_horizon_expiry_is_distinct():
    candidate = bar(5, 9)
    after_gap = replace(bar(7, 5, low="0.5"), close=Decimal("0.75"))
    waiting, _ = check(candidate, after_gap, minute=8)
    assert waiting.status == FollowThroughStatus.PENDING
    assert not waiting.followup_versions
    expired, _ = check(candidate, bar(6, 5), minute=7, horizon=1)
    assert expired.status == FollowThroughStatus.NO_FOLLOW_THROUGH


def test_horizon_must_be_a_positive_integer():
    with pytest.raises(ContractError):
        check(bar(5, 9), minute=6, horizon=True)
