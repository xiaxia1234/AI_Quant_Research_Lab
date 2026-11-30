from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

import pytest

from aql.contracts import ContractError
from aql.reentries import ReentryKind, detect_range_reentries

from .test_pivots import START, bar, snapshot


def formation(minute=5):
    return snapshot(
        bar(0, 4), bar(1, 8), bar(2, 5), bar(3, 4, low="0.5"), bar(4, 5), minute=minute,
    )


@pytest.mark.parametrize(
    ("high", "low", "kind"),
    [("5", "0.4", ReentryKind.BELOW_RANGE), ("9", "1", ReentryKind.ABOVE_RANGE)],
)
def test_single_boundary_reentry_is_evidence_with_observation_time(high, low, kind):
    observed = snapshot(bar(5, high, low=low, arrival=8), minute=8)
    (candidate,) = detect_range_reentries(formation(), observed, left=1, right=1)
    assert candidate.kind == kind
    assert candidate.occurrence_start == START + timedelta(minutes=5)
    assert candidate.available_at == START + timedelta(minutes=8)
    assert candidate.bar_version == observed.version_ids[0]


def test_gap_or_snapshot_taken_after_bar_open_blocks_detection():
    assert detect_range_reentries(
        formation(), snapshot(bar(6, 9), minute=7), left=1, right=1,
    ) == ()
    assert detect_range_reentries(
        formation(minute=6), snapshot(bar(5, 9), minute=7), left=1, right=1,
    ) == ()


def test_dual_breach_and_failed_reentry_cannot_create_candidates():
    outside = replace(bar(5, 10), close=Decimal("9"))
    for first in (outside, bar(5, 10, low="0.4")):
        observed = snapshot(first, bar(6, 9), minute=7)
        assert detect_range_reentries(formation(), observed, left=1, right=1) == ()


def test_source_mismatch_is_rejected():
    observed = snapshot(replace(bar(5, 9), source="other"), minute=6)
    with pytest.raises(ContractError):
        detect_range_reentries(formation(), observed, left=1, right=1)
