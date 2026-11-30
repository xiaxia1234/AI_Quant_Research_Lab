from dataclasses import replace
from decimal import Decimal

import pytest

from aql.contracts import ContractError
from aql.volume_evidence import VolumeStatus, detect_reentry_volume

from .test_pivots import bar, snapshot
from .test_reentries import formation


def test_volume_median_uses_only_prior_bars_and_preserves_evidence():
    base = formation()
    prior = replace(bar(5, 5), volume=Decimal("3"))
    event = replace(bar(6, 9), volume=Decimal("6"))
    future = replace(bar(7, 5), volume=Decimal("999"))
    observed = snapshot(prior, event, future, minute=8)
    (result,) = detect_reentry_volume(base, observed, left=1, right=1, lookback=2)
    assert result.status == VolumeStatus.AVAILABLE
    assert result.baseline_median == Decimal("2")
    assert result.ratio == Decimal("3")
    assert result.baseline_versions == (base.version_ids[-1], observed.version_ids[0])


@pytest.mark.parametrize(
    ("prior", "status"),
    [
        (bar(5, 5, arrival=8), VolumeStatus.LATE_BASELINE),
        (replace(bar(5, 5), volume_unit="quote"), VolumeStatus.MIXED_UNIT),
    ],
)
def test_unusable_baseline_keeps_price_candidate(prior, status):
    observed = snapshot(prior, bar(6, 9), minute=8)
    (result,) = detect_reentry_volume(formation(), observed, left=1, right=1, lookback=1)
    assert result.status == status
    assert result.ratio is None


def test_zero_baseline_is_explicit():
    observed = snapshot(replace(bar(5, 5), volume=Decimal("0")), bar(6, 9), minute=7)
    (result,) = detect_reentry_volume(formation(), observed, left=1, right=1, lookback=1)
    assert result.status == VolumeStatus.ZERO_BASELINE
    assert result.ratio is None


def test_missing_baseline_and_invalid_lookback():
    observed = snapshot(bar(5, 9), minute=6)
    (result,) = detect_reentry_volume(formation(), observed, left=1, right=1, lookback=6)
    assert result.status == VolumeStatus.MISSING_BASELINE
    with pytest.raises(ContractError):
        detect_reentry_volume(formation(), observed, left=1, right=1, lookback=True)


def test_changed_baseline_version_is_not_silently_substituted():
    observed = snapshot(replace(bar(4, 5), volume=Decimal("2")), bar(5, 9), minute=6)
    (result,) = detect_reentry_volume(formation(), observed, left=1, right=1, lookback=1)
    assert result.status == VolumeStatus.CHANGED_VERSION
    assert result.ratio is None
