"""Offline CSV validation and append-only SQLite storage. No network access."""

from __future__ import annotations

import csv
import json
import sqlite3
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TextIO

from aql.contracts import Bar, ContractError, utc_time


@dataclass(frozen=True)
class QualityIssue:
    row: int
    code: str
    message: str


@dataclass
class ImportResult:
    bars: list[Bar] = field(default_factory=list)
    issues: list[QualityIssue] = field(default_factory=list)
    total_rows: int = 0


def parse_bar(row: dict[str, str]) -> Bar:
    closed = row["closed"].strip().lower()
    if closed not in {"true", "false"}:
        raise ContractError("closed must be true or false")
    return Bar(
        symbol=row["symbol"],
        venue=row["venue"],
        timeframe_seconds=int(row["timeframe_seconds"]),
        event_time=datetime.fromisoformat(row["event_time"].replace("Z", "+00:00")),
        available_at=datetime.fromisoformat(row["available_at"].replace("Z", "+00:00")),
        **{k: Decimal(row[k]) for k in ("open", "high", "low", "close", "volume")},
        source=row["source"],
        volume_unit=row["volume_unit"],
        closed=closed == "true",
        ingested_at=(
            datetime.fromisoformat(row["ingested_at"]) if row.get("ingested_at") else None
        ),
        record_created_at=(
            datetime.fromisoformat(row["record_created_at"])
            if row.get("record_created_at")
            else None
        ),
        schema_version=row.get("schema_version", "1.0"),
    )


def read_csv(stream: TextIO) -> ImportResult:
    """Reject malformed/duplicate/out-of-order rows and report gaps without filling them."""
    reader = csv.DictReader(stream)
    required = {
        "symbol",
        "venue",
        "timeframe_seconds",
        "event_time",
        "available_at",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "volume_unit",
        "source",
        "closed",
    }
    if reader.fieldnames is None or not required.issubset(reader.fieldnames):
        raise ContractError("CSV missing required columns")
    if len(reader.fieldnames) != len(set(reader.fieldnames)):
        raise ContractError("CSV contains duplicate columns")
    result = ImportResult()
    seen = set()
    previous = {}
    for line, row in enumerate(reader, 2):
        result.total_rows += 1
        try:
            if None in row or any(value is None for value in row.values()):
                raise ContractError("CSV row column count is invalid")
            bar = parse_bar(row)
            if bar.key in seen:
                result.issues.append(QualityIssue(line, "duplicate", "duplicate bar key"))
                continue
            series = bar.key[:3]
            prior = previous.get(series)
            if prior is not None:
                step = (bar.event_time - prior).total_seconds()
                if step < bar.timeframe_seconds:
                    result.issues.append(QualityIssue(line, "order", "overlap or out-of-order"))
                    continue
                if step > bar.timeframe_seconds:
                    result.issues.append(QualityIssue(line, "gap", "missing bar interval(s)"))
            result.bars.append(bar)
            seen.add(bar.key)
            previous[series] = bar.event_time
        except (ValueError, KeyError, InvalidOperation, OverflowError, TypeError):
            result.issues.append(QualityIssue(line, "invalid", "row violates CSV/bar contract"))
    return result


def encode(bar: Bar) -> str:
    fields = asdict(bar)
    for key, value in fields.items():
        if isinstance(value, datetime):
            fields[key] = value.isoformat()
        elif isinstance(value, Decimal):
            fields[key] = str(value)
    return json.dumps(fields, sort_keys=True, separators=(",", ":"))


def decode(payload: str) -> Bar:
    values = json.loads(payload)
    values["event_time"] = datetime.fromisoformat(values["event_time"])
    values["available_at"] = datetime.fromisoformat(values["available_at"])
    for stamp in ("ingested_at", "record_created_at"):
        if values.get(stamp) is not None:
            values[stamp] = datetime.fromisoformat(values[stamp])
    for key in ("open", "high", "low", "close", "volume"):
        values[key] = Decimal(values[key])
    return Bar(**values)


class BarStore:
    """Owns a new AQL table; never overwrites existing bars or backfills their availability."""

    def __init__(self, path: Path, *, readonly: bool = False):
        path = Path(path).resolve()
        application_id = 0x41514C31
        if path.exists():
            # Inspect in read-only mode before any write: never adopt an unrelated database.
            probe = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            try:
                identity = probe.execute("PRAGMA application_id").fetchone()[0]
                if identity != application_id:
                    raise ContractError("existing database is not an AQL v1 store")
            finally:
                probe.close()
        if readonly:
            self.connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            return
        self.connection = sqlite3.connect(path)
        self.connection.execute(f"PRAGMA application_id = {application_id}")
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS aql_bars_v1 ("
            "venue TEXT, symbol TEXT, timeframe INTEGER, event TEXT, payload TEXT NOT NULL, "
            "PRIMARY KEY (venue, symbol, timeframe, event))"
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def put(self, bars: list[Bar]) -> int:
        inserted = 0
        with self.connection:
            for bar in bars:
                payload = encode(bar)
                existing = self.connection.execute(
                    "SELECT payload FROM aql_bars_v1 WHERE venue=? AND symbol=? "
                    "AND timeframe=? AND event=?",
                    bar.key,
                ).fetchone()
                if existing:
                    if existing[0] != payload:
                        raise ContractError("conflicting bar rejected; no overwrite allowed")
                    continue
                self.connection.execute(
                    "INSERT INTO aql_bars_v1 VALUES (?, ?, ?, ?, ?)", (*bar.key, payload)
                )
                inserted += 1
        return inserted

    def as_of(
        self, instant: datetime, cutoff: datetime | None = None, *, require_ingested: bool = False
    ) -> list[Bar]:
        """Filter source availability and closed intervals; unknown ingestion is not inferred."""
        utc_time(instant)
        cutoff = instant if cutoff is None else cutoff
        utc_time(cutoff)
        bars = [
            decode(row[0])
            for row in self.connection.execute(
                "SELECT payload FROM aql_bars_v1 ORDER BY venue, symbol, timeframe, event"
            )
        ]
        return [
            bar
            for bar in bars
            if bar.available_at <= instant
            and bar.event_time + timedelta(seconds=bar.timeframe_seconds) <= cutoff
            and (bar.ingested_at is not None or not require_ingested)
            and (bar.ingested_at is None or bar.ingested_at <= instant)
        ]
