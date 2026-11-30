"""Versioned closed-bar contracts with explicit point-in-time availability."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal


class ContractError(ValueError):
    """A value violates the data contract."""


def utc_time(value: datetime) -> None:
    if not isinstance(value, datetime) or value.tzinfo is None:
        raise ContractError("timestamp must be timezone-aware UTC")
    if value.utcoffset() != timedelta(0):
        raise ContractError("timestamp must use UTC offset zero")


@dataclass(frozen=True)
class Bar:
    """A closed OHLCV bar; event_time is interval start, available_at is observation time."""

    symbol: str
    venue: str
    timeframe_seconds: int
    event_time: datetime
    available_at: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal
    source: str
    volume_unit: str
    ingested_at: datetime | None = None
    record_created_at: datetime | None = None
    closed: bool = True
    schema_version: str = "1.0"

    def __post_init__(self) -> None:
        if self.schema_version != "1.0":
            raise ContractError("unsupported schema version")
        if any(
            not isinstance(x, str) or not x.strip() for x in (self.symbol, self.venue, self.source)
        ):
            raise ContractError("symbol, venue and source must be nonempty")
        if type(self.timeframe_seconds) is not int or self.timeframe_seconds <= 0:
            raise ContractError("timeframe_seconds must be a positive integer")
        if self.closed is not True:
            raise ContractError("only closed bars are supported")
        if self.volume_unit not in {"base", "quote", "contracts", "trade_count"}:
            raise ContractError("explicit supported volume_unit is required")
        for stamp in (self.ingested_at, self.record_created_at):
            if stamp is not None:
                utc_time(stamp)
        utc_time(self.event_time)
        utc_time(self.available_at)
        if self.available_at < self.event_time + timedelta(seconds=self.timeframe_seconds):
            raise ContractError("available_at precedes bar close")
        values = (self.open, self.high, self.low, self.close, self.volume)
        if any(not isinstance(x, Decimal) or not x.is_finite() for x in values):
            raise ContractError("OHLCV must contain finite Decimal values")
        if min(values[:4]) <= 0 or self.volume < 0:
            raise ContractError("prices must be positive and volume nonnegative")
        if self.low > min(self.open, self.close) or self.high < max(self.open, self.close):
            raise ContractError("OHLC range is inconsistent")
        if self.low > self.high:
            raise ContractError("low exceeds high")

    @property
    def key(self) -> tuple[str, str, int, str]:
        return (self.venue, self.symbol, self.timeframe_seconds, self.event_time.isoformat())
