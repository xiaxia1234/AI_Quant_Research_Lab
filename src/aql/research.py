"""Validated research input/output contracts and analyzer protocols, not algorithms.

Version labels/evidence references are caller assertions; these DTOs do not certify
custody or statistical accuracy. No confidence value is interpreted as a probability.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal
from enum import StrEnum
from typing import Protocol

from aql.contracts import Bar, ContractError, utc_time


def text(value: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise ContractError("explicit nonempty identifier or rule is required")


def immutable(items: tuple, kind: type) -> None:
    if type(items) is not tuple or any(not isinstance(item, kind) for item in items):
        raise ContractError("contract collections must be immutable typed tuples")


class Structure(StrEnum):
    ACCUMULATION = "accumulation"
    DISTRIBUTION = "distribution"
    REACCUMULATION = "reaccumulation"
    REDISTRIBUTION = "redistribution"


class EventLifecycle(StrEnum):
    CANDIDATE = "candidate"
    PRELIMINARY = "preliminary"
    VALIDATED = "validated"
    INVALIDATED = "invalidated"


class Certainty(StrEnum):
    CLEAR = "clear"
    CONTESTED = "contested"
    UNRESOLVED = "unresolved"


class SwingStatus(StrEnum):
    CANDIDATE = "candidate"
    CONFIRMED = "confirmed"
    INVALIDATED = "invalidated"
    SUPERSEDED = "superseded"


class Polarity(StrEnum):
    SUPPORT = "support"
    AGAINST = "against"
    NEUTRAL = "neutral"
    AMBIGUOUS = "ambiguous"


@dataclass(frozen=True)
class MarketSnapshot:
    snapshot_id: str
    bars: tuple[Bar, ...]
    version_ids: tuple[str, ...]
    as_of: datetime
    cutoff: datetime
    product: str
    knowledge: str = "observed"
    schema_version: str = "1.0"

    def __post_init__(self) -> None:
        text(self.snapshot_id)
        text(self.product)
        if self.schema_version != "1.0" or self.knowledge not in {"observed", "source"}:
            raise ContractError("unsupported snapshot schema or knowledge policy")
        immutable(self.bars, Bar)
        immutable(self.version_ids, str)
        if not self.bars or len(self.bars) != len(self.version_ids):
            raise ContractError("each bar requires an explicit data version reference")
        if len(set(self.version_ids)) != len(self.version_ids):
            raise ContractError("snapshot data version references must be unique")
        for version in self.version_ids:
            text(version)
        utc_time(self.as_of)
        utc_time(self.cutoff)
        if self.cutoff > self.as_of:
            raise ContractError("cutoff cannot exceed as_of")
        identities = {(bar.venue, bar.symbol, bar.source) for bar in self.bars}
        if len(identities) != 1:
            raise ContractError("snapshot must isolate venue, symbol and data source")
        if len({bar.key for bar in self.bars}) != len(self.bars):
            raise ContractError("duplicate bars are not allowed in a snapshot")
        for bar in self.bars:
            if (
                bar.event_time + timedelta(seconds=bar.timeframe_seconds) > self.cutoff
                or bar.available_at > self.as_of
            ):
                raise ContractError("snapshot contains unclosed or unavailable data")
            if self.knowledge == "observed" and bar.ingested_at is None:
                raise ContractError("observed snapshot requires known ingestion for every bar")
            if bar.ingested_at is not None and bar.ingested_at > self.as_of:
                raise ContractError("snapshot contains data not yet locally observed")

    @property
    def source_replay_assumption(self) -> bool:
        return self.knowledge == "source"


@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    polarity: Polarity
    available_at: datetime
    data_versions: tuple[str, ...]
    rule_ref: str

    def __post_init__(self) -> None:
        text(self.evidence_id)
        text(self.rule_ref)
        if not isinstance(self.polarity, Polarity):
            raise ContractError("evidence polarity must be explicit")
        utc_time(self.available_at)
        immutable(self.data_versions, str)
        if not self.data_versions:
            raise ContractError("evidence must reference concrete input versions")
        for item in self.data_versions:
            text(item)


@dataclass(frozen=True)
class StructureCandidate:
    candidate_id: str
    structure: Structure
    evidence_ids: tuple[str, ...]
    certainty: Certainty = Certainty.UNRESOLVED

    def __post_init__(self) -> None:
        text(self.candidate_id)
        if not isinstance(self.structure, Structure) or not isinstance(self.certainty, Certainty):
            raise ContractError("invalid structure or certainty")
        immutable(self.evidence_ids, str)
        if not self.evidence_ids:
            raise ContractError("structure hypothesis requires evidence")


@dataclass(frozen=True)
class Event:
    event_id: str
    event_type: str
    lifecycle: EventLifecycle
    certainty: Certainty
    evidence_ids: tuple[str, ...]
    invalidation_rules: tuple[str, ...]

    def __post_init__(self) -> None:
        text(self.event_id)
        text(self.event_type)
        if not isinstance(self.lifecycle, EventLifecycle) or not isinstance(
            self.certainty, Certainty
        ):
            raise ContractError("event lifecycle and certainty are separate explicit dimensions")
        immutable(self.evidence_ids, str)
        immutable(self.invalidation_rules, str)
        if not self.evidence_ids or not self.invalidation_rules:
            raise ContractError("event requires evidence and explicit invalidation rules")
        for rule in self.invalidation_rules:
            text(rule)


@dataclass(frozen=True)
class Swing:
    swing_id: str
    start: datetime
    end: datetime
    start_price: Decimal
    end_price: Decimal
    available_at: datetime
    status: SwingStatus
    data_versions: tuple[str, ...]

    def __post_init__(self) -> None:
        text(self.swing_id)
        for stamp in (self.start, self.end, self.available_at):
            utc_time(stamp)
        if self.start >= self.end or self.available_at < self.end:
            raise ContractError("swing time boundaries are inconsistent")
        for price in (self.start_price, self.end_price):
            if not isinstance(price, Decimal) or not price.is_finite() or price <= 0:
                raise ContractError("swing prices must be finite positive Decimal")
        if not isinstance(self.status, SwingStatus):
            raise ContractError("invalid swing status")
        immutable(self.data_versions, str)
        if not self.data_versions:
            raise ContractError("swing must reference input versions")


@dataclass(frozen=True)
class Confidence:
    kind: str = "unrated"
    score: Decimal | None = None
    experiment_ref: str | None = None

    def __post_init__(self) -> None:
        if self.kind not in {"unrated", "uncalibrated"}:
            raise ContractError("only unrated or uncalibrated confidence is supported")
        if self.kind == "unrated" and (self.score is not None or self.experiment_ref is not None):
            raise ContractError("unrated confidence cannot have a score or experiment")
        if self.kind == "uncalibrated":
            if not isinstance(self.score, Decimal) or not self.score.is_finite():
                raise ContractError(
                    "uncalibrated score must be a finite Decimal, not a probability"
                )
            text(self.experiment_ref)


@dataclass(frozen=True)
class RuleCheck:
    rule_ref: str
    outcome: str

    def __post_init__(self) -> None:
        text(self.rule_ref)
        if self.outcome not in {"pass", "fail", "not_evaluated"}:
            raise ContractError("invalid rule check outcome")


@dataclass(frozen=True)
class WaveCount:
    """Counting hypothesis; pivot_input_data_versions are raw inputs, not Pivot entities.

    No pivot registry or confirmed pivot-version contract is implemented here.
    """

    count_id: str
    degree: str
    swing_ids: tuple[str, ...]
    pivot_input_data_versions: tuple[str, ...]
    rule_checks: tuple[RuleCheck, ...]
    invalidation_rules: tuple[str, ...]
    confidence: Confidence = Confidence()

    def __post_init__(self) -> None:
        text(self.count_id)
        text(self.degree)
        for items in (self.swing_ids, self.pivot_input_data_versions, self.invalidation_rules):
            immutable(items, str)
            if not items:
                raise ContractError(
                    "wave counts require swings, pivot-related inputs and invalidation rules"
                )
            for item in items:
                text(item)
        immutable(self.rule_checks, RuleCheck)
        if not self.rule_checks or not isinstance(self.confidence, Confidence):
            raise ContractError("wave count requires explicit rule checks and confidence label")


@dataclass(frozen=True)
class ResearchResult:
    snapshot: MarketSnapshot
    decision_at: datetime
    output_available_at: datetime
    evidence: tuple[Evidence, ...] = ()
    structures: tuple[StructureCandidate, ...] = ()
    events: tuple[Event, ...] = ()
    swings: tuple[Swing, ...] = ()
    wave_counts: tuple[WaveCount, ...] = ()
    schema_version: str = "1.0"

    def __post_init__(self) -> None:
        if not isinstance(self.snapshot, MarketSnapshot) or self.schema_version != "1.0":
            raise ContractError("result requires a supported immutable snapshot")
        utc_time(self.decision_at)
        utc_time(self.output_available_at)
        if not self.snapshot.as_of <= self.decision_at <= self.output_available_at:
            raise ContractError("knowledge <= decision <= output availability is required")
        for items, kind in (
            (self.evidence, Evidence),
            (self.structures, StructureCandidate),
            (self.events, Event),
            (self.swings, Swing),
            (self.wave_counts, WaveCount),
        ):
            immutable(items, kind)
        evidence_ids = {item.evidence_id for item in self.evidence}
        swing_ids = {item.swing_id for item in self.swings}
        versions = set(self.snapshot.version_ids)
        for items, ids in (
            (self.evidence, evidence_ids),
            (self.swings, swing_ids),
            (self.structures, {item.candidate_id for item in self.structures}),
            (self.events, {item.event_id for item in self.events}),
            (self.wave_counts, {item.count_id for item in self.wave_counts}),
        ):
            if len(items) != len(ids):
                raise ContractError("duplicate output identifiers are not allowed")
        inputs = dict(zip(self.snapshot.version_ids, self.snapshot.bars, strict=True))
        for item in (*self.evidence, *self.swings):
            references = item.data_versions
            if item.available_at > self.snapshot.as_of or not set(references).issubset(versions):
                raise ContractError("unavailable evidence/swing or unknown input version")
            for reference in references:
                bar = inputs[reference]
                earliest = max(bar.available_at, bar.ingested_at or bar.available_at)
                if item.available_at < earliest:
                    raise ContractError(
                        "evidence/swing cannot precede referenced data availability"
                    )
        for item in (*self.structures, *self.events):
            if not set(item.evidence_ids).issubset(evidence_ids):
                raise ContractError("unknown evidence reference")
        for item in self.wave_counts:
            if not set(item.swing_ids).issubset(swing_ids) or not set(
                item.pivot_input_data_versions
            ).issubset(versions):
                raise ContractError(
                    "wave count references unknown swing or pivot-related input data version"
                )


class WyckoffAnalyzer(Protocol):
    def analyze(self, snapshot: MarketSnapshot) -> ResearchResult:
        """Produce evidence-bearing hypotheses without execution capability."""
        ...


class ElliottAnalyzer(Protocol):
    def analyze(self, snapshot: MarketSnapshot) -> ResearchResult:
        """Produce alternative counts and explicit invalidation; never authorize an order."""
        ...
