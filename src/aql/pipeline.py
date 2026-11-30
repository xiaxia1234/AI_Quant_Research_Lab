"""Offline revision JSONL validation, atomic import, and read-only knowledge views.

Import retains all validated revisions, including future releases, without silently
filtering history. Query applies the explicit as-of policy. History is full audit.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, fields
from datetime import datetime, timedelta
from decimal import DecimalException
from pathlib import Path
from typing import Any

from aql.contracts import Bar, utc_time
from aql.revisions import KNOWLEDGE_POLICIES, Revision, RevisionStore, decode, encode


class PipelineError(ValueError):
    """Stable error code; never retains untrusted rows or exception text."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


@dataclass(frozen=True)
class Dataset:
    revisions: tuple[Revision, ...]
    sha256: str
    rows: int


def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for name, value in pairs:
        if name in result:
            raise PipelineError("duplicate_json_key")
        result[name] = value
    return result


def validate_revision_jsonl(path: Path) -> Dataset:
    """Decode every nonblank line before any destination store is opened for writing."""
    data = Path(path).read_bytes()
    revisions = []
    for line in data.decode("utf-8-sig").splitlines():
        if not line.strip():
            continue
        try:
            values = json.loads(line, object_pairs_hook=unique_object)
            if not isinstance(values, dict):
                raise PipelineError("invalid_revision_row")
            required_revision = {item.name for item in fields(Revision)}
            required_bar = {item.name for item in fields(Bar)}
            if (
                set(values) != required_revision
                or not isinstance(values.get("bar"), dict)
                or set(values["bar"]) != required_bar
            ):
                # Even unknown values must be explicit nulls; do not fill metadata defaults.
                raise PipelineError("missing_or_unknown_metadata")
            revisions.append(decode(json.dumps(values)))
        except PipelineError:
            raise
        except (
            ValueError,
            KeyError,
            TypeError,
            AttributeError,
            OverflowError,
            DecimalException,
        ) as exc:
            raise PipelineError("invalid_revision_row") from exc
    if not revisions:
        raise PipelineError("empty_dataset")
    return Dataset(tuple(revisions), hashlib.sha256(data).hexdigest(), len(revisions))


def check_policy(as_of: datetime, knowledge: str, cutoff: datetime | None) -> datetime:
    utc_time(as_of)
    cutoff = as_of if cutoff is None else cutoff
    utc_time(cutoff)
    if knowledge not in KNOWLEDGE_POLICIES:
        raise PipelineError("unsupported_knowledge_policy")
    return cutoff


def combined_preflight(existing: list[Revision], incoming: tuple[Revision, ...]) -> list[Revision]:
    """Verify all IDs, source identities and parents, returning parent-first new records."""
    by_id = {item.version_id: item for item in existing}
    by_number = {(*item.identity, item.revision_number): item.version_id for item in existing}
    fresh = []
    for item in incoming:
        previous = by_id.get(item.version_id)
        if previous is not None:
            if encode(previous) != encode(item):
                raise PipelineError("version_conflict")
            continue
        identity = (*item.identity, item.revision_number)
        if identity in by_number:
            raise PipelineError("revision_identity_conflict")
        by_id[item.version_id] = item
        by_number[identity] = item.version_id
        fresh.append(item)
    for item in fresh:
        if item.parent_version_id is None:
            continue
        parent = by_id.get(item.parent_version_id)
        if parent is None:
            raise PipelineError("missing_parent")
        if (
            parent.identity != item.identity
            or parent.revision_number + 1 != item.revision_number
            or parent.available_at > item.available_at
        ):
            raise PipelineError("invalid_parent")
    return sorted(fresh, key=lambda item: item.revision_number)


def import_revisions(
    path: Path,
    database: Path,
    *,
    as_of: datetime,
    knowledge: str = "observed",
    cutoff: datetime | None = None,
) -> dict[str, Any]:
    cutoff = check_policy(as_of, knowledge, cutoff)
    dataset = validate_revision_jsonl(path)
    if knowledge == "observed" and any(item.ingested_at is None for item in dataset.revisions):
        raise PipelineError("unknown_revision_ingestion")
    existing = []
    if Path(database).exists():
        store = RevisionStore(database, readonly=True)
        try:
            existing = store.history()
        finally:
            store.close()
    fresh = combined_preflight(existing, dataset.revisions)
    # All parsing/parent/conflict checks have passed; future records are deliberately retained.
    store = RevisionStore(database)
    try:
        inserted = store.append(fresh)
        visible = store.latest(as_of, knowledge=knowledge, cutoff=cutoff)
        count = len(store.history())
    finally:
        store.close()
    future = sum(
        item.available_at > as_of
        or item.bar.event_time + timedelta(seconds=item.bar.timeframe_seconds) > cutoff
        or (item.ingested_at is not None and item.ingested_at > as_of)
        for item in dataset.revisions
    )
    return {
        "status": "ok",
        "schema_version": "1.0",
        "dataset_sha256": dataset.sha256,
        "rows": dataset.rows,
        "inserted": inserted,
        "stored_count": count,
        "visible_count": len(visible),
        "future_count": future,
        "import_policy": "retain_all_validated_revisions",
        "knowledge": knowledge,
        "source_replay_assumption": knowledge == "source",
        "as_of": as_of.isoformat(),
        "cutoff": cutoff.isoformat(),
    }


def query_revisions(
    database: Path,
    *,
    as_of: datetime,
    knowledge: str = "observed",
    cutoff: datetime | None = None,
    history: bool = False,
) -> dict[str, Any]:
    cutoff = check_policy(as_of, knowledge, cutoff)
    store = RevisionStore(database, readonly=True)
    try:
        visible = store.latest(as_of, knowledge=knowledge, cutoff=cutoff)
        records = store.history() if history else visible
    finally:
        store.close()
    visible_ids = {item.version_id for item in visible}
    return {
        "status": "ok",
        "schema_version": "1.0",
        "count": len(records),
        "knowledge": knowledge,
        "as_of": as_of.isoformat(),
        "cutoff": cutoff.isoformat(),
        "view": "full_audit_not_asof" if history else "latest_visible_asof",
        "source_replay_assumption": knowledge == "source",
        "revisions": [
            {**json.loads(encode(item)), "selected_as_of": item.version_id in visible_ids}
            for item in records
        ],
    }
