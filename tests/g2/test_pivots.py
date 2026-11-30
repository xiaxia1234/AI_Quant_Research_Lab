from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest

from aql.contracts import Bar, ContractError
from aql.pivots import Direction, detect_pivots
from aql.research import MarketSnapshot, SwingStatus

START = datetime(2026, 1, 1, tzinfo=UTC)


def bar(index, high, *, arrival=None, timeframe=60, low="1"):
    start = START + timedelta(minutes=index)
    close = start + timedelta(seconds=timeframe)
    observed = close if arrival is None else START + timedelta(minutes=arrival)
    return Bar(
        "SYNTH", "fixture", timeframe, start, close, Decimal("2"), Decimal(high),
        Decimal(low), Decimal("2"), Decimal("1"), "fixture", "base", ingested_at=observed,
    )


def snapshot(*bars, minute):
    stamp = START + timedelta(minutes=minute)
    versions = tuple(f"{item.event_time}:{item.timeframe_seconds}" for item in bars)
    return MarketSnapshot("fixture", bars, versions, stamp, stamp, "synthetic")


def high_at(result, index):
    start = START + timedelta(minutes=index)
    return [
        item for item in result.transitions
        if item.direction == Direction.HIGH and item.occurrence_start == start
    ]


def test_candidate_then_confirm_at_late_ingestion():
    left, anchor, first, last = bar(0, 3), bar(1, 7), bar(2, 5), bar(3, 4, arrival=8)
    early = detect_pivots(snapshot(left, anchor, first, minute=4), left=1, right=2)
    late = detect_pivots(snapshot(last, anchor, left, first, minute=8), left=1, right=2)
    candidate, confirmation = high_at(late, 1)
    assert high_at(early, 1) == [candidate]
    assert candidate.status == SwingStatus.CANDIDATE
    assert confirmation.status == SwingStatus.CONFIRMED
    assert candidate.pivot_id == confirmation.pivot_id
    assert candidate.version_id != confirmation.version_id
    assert confirmation.available_at == START + timedelta(minutes=8)
    assert len(confirmation.evidence_versions) == 4
    with pytest.raises(ContractError):
        snapshot(left, anchor, first, last, minute=7)


@pytest.mark.parametrize("right_high", [7, 8])
def test_equal_or_higher_right_bar_invalidates(right_high):
    data = snapshot(bar(0, 3), bar(1, 7), bar(2, right_high), minute=3)
    found = high_at(detect_pivots(data, left=1, right=2), 1)
    assert [item.status for item in found] == [SwingStatus.CANDIDATE, SwingStatus.INVALIDATED]


def test_gap_and_other_timeframe_do_not_fill_right_window():
    data = snapshot(bar(0, 3), bar(1, 7), bar(3, 9), bar(2, 8, timeframe=120), minute=4)
    found = high_at(detect_pivots(data, left=1, right=1), 1)
    assert [item.status for item in found] == [SwingStatus.CANDIDATE]


def test_unclosed_high_timeframe_bar_is_rejected():
    with pytest.raises(ContractError):
        snapshot(bar(0, 3, timeframe=120), minute=1)


def test_confirmed_pivot_survives_later_high_and_dual_extrema_are_kept():
    data = snapshot(
        bar(0, 3), bar(1, 7, low="0.5"), bar(2, 4), bar(3, 9), minute=4,
    )
    result = detect_pivots(data, left=1, right=1)
    assert high_at(result, 1)[-1].status == SwingStatus.CONFIRMED
    assert {
        item.direction for item in result.transitions
        if item.occurrence_start == START + timedelta(minutes=1)
        and item.status == SwingStatus.CONFIRMED
    } == {Direction.HIGH, Direction.LOW}


@pytest.mark.parametrize("window", [0, -1, True, 1.5])
def test_invalid_windows_are_rejected(window):
    with pytest.raises(ContractError):
        detect_pivots(snapshot(bar(0, 3), minute=1), left=window, right=1)
