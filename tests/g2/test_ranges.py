from datetime import timedelta
from decimal import Decimal

from aql.ranges import detect_range_candidates

from .test_pivots import START, bar, snapshot


def test_range_uses_confirmed_anchors_and_waits_for_delayed_evidence():
    bars = (bar(0, 4), bar(1, 8), bar(2, 5), bar(3, 4, low="0.5"))
    tail = bar(4, 5, arrival=7)
    early = snapshot(*bars, minute=5)
    assert detect_range_candidates(early, left=1, right=1) == ()
    (candidate,) = detect_range_candidates(snapshot(*bars, tail, minute=7), left=1, right=1)
    assert (candidate.lower, candidate.upper) == (Decimal("0.5"), Decimal("8"))
    assert candidate.start == START + timedelta(minutes=1)
    assert candidate.end == START + timedelta(minutes=4)
    assert candidate.available_at == START + timedelta(minutes=7)
    assert len(candidate.evidence_versions) == 5


def test_gap_between_confirmed_pivots_blocks_candidate():
    data = snapshot(
        bar(0, 4), bar(1, 8), bar(2, 5),
        bar(4, 6), bar(5, 5, low="0.5"), bar(6, 6), minute=7,
    )
    assert detect_range_candidates(data, left=1, right=1) == ()


def test_dual_pivot_does_not_imply_two_ordered_anchors():
    data = snapshot(bar(0, 4), bar(1, 8, low="0.5"), bar(2, 5), minute=3)
    assert detect_range_candidates(data, left=1, right=1) == ()


def test_opposite_anchors_must_share_timeframe():
    data = snapshot(
        bar(0, 4), bar(1, 8), bar(2, 5),
        bar(0, 5, timeframe=120), bar(2, 5, timeframe=120, low="0.5"),
        bar(4, 5, timeframe=120), minute=6,
    )
    assert detect_range_candidates(data, left=1, right=1) == ()
