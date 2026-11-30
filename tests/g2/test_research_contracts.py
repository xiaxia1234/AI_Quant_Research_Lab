import unittest
from dataclasses import FrozenInstanceError, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from aql.contracts import Bar, ContractError
from aql.research import (
    Certainty,
    Confidence,
    ElliottAnalyzer,
    Event,
    EventLifecycle,
    Evidence,
    MarketSnapshot,
    Polarity,
    ResearchResult,
    RuleCheck,
    Structure,
    StructureCandidate,
    Swing,
    SwingStatus,
    WaveCount,
    WyckoffAnalyzer,
)

BASE = datetime(2026, 1, 1, tzinfo=UTC)
ASOF = BASE + timedelta(minutes=10)


def snapshot():
    bar = Bar(
        "SYNTH",
        "fixture",
        60,
        BASE,
        BASE + timedelta(minutes=1),
        Decimal("10"),
        Decimal("12"),
        Decimal("9"),
        Decimal("11"),
        Decimal("2"),
        "synthetic",
        "base",
        ingested_at=BASE + timedelta(seconds=70),
    )
    higher = replace(
        bar,
        timeframe_seconds=300,
        available_at=BASE + timedelta(minutes=5),
        ingested_at=BASE + timedelta(seconds=310),
    )
    return MarketSnapshot(
        "fixture:one",
        (bar, higher),
        ("bar:v1", "higher:v1"),
        ASOF,
        BASE + timedelta(minutes=5),
        "USD_M_LINEAR",
    )


def evidence(polarity=Polarity.SUPPORT):
    return Evidence("e:" + polarity.value, polarity, ASOF, ("bar:v1",), "fixture:rule")


def result(**kwargs):
    return ResearchResult(snapshot(), ASOF, ASOF + timedelta(seconds=1), **kwargs)


class SnapshotTests(unittest.TestCase):
    def test_multiple_timeframes_share_one_knowledge_boundary(self):
        item = snapshot()
        self.assertEqual({bar.timeframe_seconds for bar in item.bars}, {60, 300})
        self.assertFalse(item.source_replay_assumption)
        with self.assertRaises(FrozenInstanceError):
            item.product = "other"
        with self.assertRaises(FrozenInstanceError):
            item.bars[0].source = "other"
        with self.assertRaises(ContractError):
            replace(item, bars=list(item.bars))
        with self.assertRaises(ContractError):
            replace(item, version_ids=list(item.version_ids))

    def test_future_unclosed_high_period_and_unknown_ingestion(self):
        item = snapshot()
        cases = [
            {"as_of": BASE},
            {"cutoff": BASE + timedelta(minutes=2)},
            {"as_of": datetime(2026, 1, 1)},
            {"version_ids": ("same", "same")},
            {"bars": (replace(item.bars[0], ingested_at=None), item.bars[1])},
            {
                "bars": (
                    replace(item.bars[0], ingested_at=ASOF + timedelta(seconds=1)),
                    item.bars[1],
                )
            },
            {"bars": (item.bars[0], replace(item.bars[1], source="other"))},
            {"bars": (item.bars[0], replace(item.bars[1], symbol="DIFFERENT"))},
        ]
        for changes in cases:
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                replace(item, **changes)
        source = replace(
            item, knowledge="source", bars=(replace(item.bars[0], ingested_at=None), item.bars[1])
        )
        self.assertTrue(source.source_replay_assumption)


class ResearchOutputTests(unittest.TestCase):
    def test_positive_and_contradictory_evidence_and_competing_structures(self):
        support = evidence()
        against = evidence(Polarity.AGAINST)
        candidates = tuple(
            StructureCandidate(kind.value, kind, (support.evidence_id, against.evidence_id))
            for kind in Structure
        )
        outcome = result(evidence=(support, against), structures=candidates)
        self.assertEqual(len(outcome.structures), 4)
        self.assertEqual(outcome.structures[0].certainty, Certainty.UNRESOLVED)

    def test_event_lifecycle_and_certainty_do_not_collapse(self):
        item = evidence()
        event = Event(
            "event:one",
            "Spring",
            EventLifecycle.VALIDATED,
            Certainty.CONTESTED,
            (item.evidence_id,),
            ("fixture:invalidation-rule",),
        )
        outcome = result(evidence=(item,), events=(event,))
        self.assertEqual(outcome.events[0].lifecycle, EventLifecycle.VALIDATED)
        self.assertEqual(outcome.events[0].certainty, Certainty.CONTESTED)
        self.assertNotEqual(SwingStatus.SUPERSEDED, SwingStatus.INVALIDATED)
        with self.assertRaises(ContractError):
            replace(event, lifecycle="confirmed")

    def test_future_evidence_unknown_versions_and_early_evidence_rejected(self):
        item = evidence()
        for change in (
            {"available_at": ASOF + timedelta(seconds=1)},
            {"available_at": BASE},
            {"data_versions": ("unknown",)},
        ):
            with self.subTest(change=change), self.assertRaises(ContractError):
                result(evidence=(replace(item, **change),))
        with self.assertRaises(ContractError):
            ResearchResult(snapshot(), ASOF - timedelta(seconds=1), ASOF)
        with self.assertRaises(ContractError):
            ResearchResult(snapshot(), ASOF, ASOF - timedelta(seconds=1))

    def test_alternative_wave_counts_with_unrated_or_uncalibrated_scores(self):
        swing = Swing(
            "swing:one",
            BASE,
            BASE + timedelta(minutes=1),
            Decimal("10"),
            Decimal("11"),
            ASOF,
            SwingStatus.SUPERSEDED,
            ("bar:v1",),
        )
        primary = WaveCount(
            "count:one",
            "fixture-degree",
            ("swing:one",),
            ("bar:v1",),
            (RuleCheck("fixture:rule", "not_evaluated"),),
            ("fixture:invalidation",),
        )
        alternate = replace(
            primary,
            count_id="count:two",
            confidence=Confidence("uncalibrated", Decimal("7"), "fixture:experiment"),
        )
        outcome = result(swings=(swing,), wave_counts=(primary, alternate))
        self.assertEqual(len(outcome.wave_counts), 2)
        self.assertIsNone(outcome.wave_counts[0].confidence.score)
        self.assertEqual(outcome.wave_counts[1].confidence.score, Decimal("7"))
        for confidence in (
            lambda: Confidence("probability", Decimal("0.9")),
            lambda: Confidence("unrated", Decimal("0.9")),
            lambda: Confidence("uncalibrated", Decimal("NaN"), "experiment"),
        ):
            with self.assertRaises(ContractError):
                confidence()
        with self.assertRaises(ContractError):
            result(swings=(swing,), wave_counts=(replace(primary, swing_ids=("unknown",)),))

    def test_contracts_do_not_supply_dummy_algorithms(self):
        with self.assertRaises(TypeError):
            WyckoffAnalyzer()
        with self.assertRaises(TypeError):
            ElliottAnalyzer()
        with self.assertRaises(ContractError):
            result(evidence=[evidence()])
