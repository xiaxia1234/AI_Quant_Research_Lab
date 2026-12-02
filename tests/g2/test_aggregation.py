from dataclasses import replace
from datetime import timedelta
from decimal import Decimal

import pytest

from aql.aggregation import BucketStatus, aggregate_bars
from aql.contracts import ContractError

from .test_pivots import START, bar, snapshot


def aggregate(*bars, minute, target=120):
    return aggregate_bars(
        snapshot(*bars, minute=minute), child_seconds=60, target_seconds=target, origin=START,
    )


def test_complete_buckets_respect_order_and_half_open_boundaries():
    first = replace(bar(0, 4), volume=Decimal("1.5"))
    second = replace(bar(1, 6, low="0.5"), close=Decimal("3"), volume=Decimal("2.5"))
    complete, partial = aggregate(bar(2, 5), second, first, minute=3)
    assert complete.status == BucketStatus.COMPLETE
    assert complete.bar is not None and complete.version_id
    assert (complete.bar.open, complete.bar.high, complete.bar.low, complete.bar.close) == (
        Decimal("2"), Decimal("6"), Decimal("0.5"), Decimal("3"),
    )
    assert complete.bar.volume == Decimal("4")
    assert partial.start == START + timedelta(minutes=2)
    assert partial.status == BucketStatus.PARTIAL and partial.bar is None


def test_late_child_delays_complete_bucket():
    first, late = bar(0, 4), bar(1, 6, arrival=4)
    (before,) = aggregate(first, minute=2)
    (after,) = aggregate(first, late, minute=4)
    assert before.status == BucketStatus.GAP
    assert after.bar is not None
    assert after.bar.available_at == START + timedelta(minutes=4)
    assert after.bar.record_created_at is None


def test_different_source_timeframe_cannot_fill_gap():
    (bucket,) = aggregate(bar(0, 4), bar(1, 6, timeframe=120), minute=3)
    assert bucket.status == BucketStatus.GAP and bucket.bar is None


def test_mixed_volume_units_do_not_produce_an_ohlcv_bar():
    (bucket,) = aggregate(bar(0, 4), replace(bar(1, 6), volume_unit="quote"), minute=2)
    assert bucket.status == BucketStatus.MIXED_VOLUME_UNITS and bucket.bar is None


def test_version_depends_on_constituent_versions():
    data = snapshot(bar(0, 4), bar(1, 6), minute=2)
    config = {"child_seconds": 60, "target_seconds": 120, "origin": START}
    original = aggregate_bars(data, **config)[0]
    revised = aggregate_bars(replace(data, version_ids=("rev-0", "rev-1")), **config)[0]
    assert original.version_id != revised.version_id
    assert revised.child_versions == ("rev-0", "rev-1")


def test_nonmultiple_and_misaligned_child_are_rejected():
    with pytest.raises(ContractError):
        aggregate(bar(0, 4), minute=1, target=90)
    shifted = START + timedelta(seconds=10)
    item = replace(bar(0, 4), event_time=shifted, available_at=shifted + timedelta(minutes=1))
    with pytest.raises(ContractError):
        aggregate(item, minute=2)
