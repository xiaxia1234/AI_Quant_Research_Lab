"""Append-only, source-isolated closed-bar revisions and explicit knowledge policies.

Evidence labels are supplied by callers, not certified by this module. A revision's
availability and ingestion are independent of the embedded bar's original times.
No network, account access or revision overwrite is supported.
"""

from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from uuid import UUID

from aql.contracts import Bar, ContractError, utc_time
from aql.data import decode as decode_bar
from aql.data import encode as encode_bar

APPLICATION_ID = 0x41515231
KNOWLEDGE_POLICIES = {"observed", "source"}
EVIDENCE_KINDS = {"synthetic", "source_record", "user_supplied", "unverified"}


@dataclass(frozen=True)
class Revision:
    bar: Bar
    revision_number: int
    version_id: str
    available_at: datetime
    ingested_at: datetime | None
    evidence_kind: str
    source_ref: str
    parent_version_id: str | None = None
    schema_version: str = "1.0"

    def __post_init__(self) -> None:
        if not isinstance(self.bar, Bar) or self.schema_version != "1.0":
            raise ContractError("revision requires a supported Bar and schema version")
        if type(self.revision_number) is not int or self.revision_number < 1:
            raise ContractError("revision_number must be a positive integer")
        for identity in (self.version_id, self.parent_version_id):
            if identity is not None:
                try:
                    if not isinstance(identity, str) or str(UUID(identity)) != identity:
                        raise ValueError
                except (ValueError, TypeError, AttributeError) as exc:
                    raise ContractError(
                        "version identifiers must be canonical UUID strings"
                    ) from exc
        if self.version_id is None:
            raise ContractError("version_id is required")
        if self.parent_version_id == self.version_id:
            raise ContractError("a revision cannot be its own parent")
        if (self.revision_number == 1) != (self.parent_version_id is None):
            raise ContractError("only revision one may omit a parent")
        utc_time(self.available_at)
        if self.available_at < self.bar.available_at:
            raise ContractError("revision availability cannot precede bar availability")
        if self.ingested_at is not None:
            utc_time(self.ingested_at)
            if self.ingested_at < self.available_at:
                raise ContractError("revision ingestion cannot precede revision availability")
        if self.evidence_kind not in EVIDENCE_KINDS:
            raise ContractError("explicit supported evidence_kind is required")
        if not isinstance(self.source_ref, str) or not self.source_ref.strip():
            raise ContractError("source_ref is required")

    @property
    def identity(self) -> tuple[str, str, int, str, str]:
        return (*self.bar.key, self.bar.source)


def encode(revision: Revision) -> str:
    return json.dumps(
        {
            "bar": json.loads(encode_bar(revision.bar)),
            "revision_number": revision.revision_number,
            "version_id": revision.version_id,
            "parent_version_id": revision.parent_version_id,
            "available_at": revision.available_at.isoformat(),
            "ingested_at": revision.ingested_at.isoformat() if revision.ingested_at else None,
            "evidence_kind": revision.evidence_kind,
            "source_ref": revision.source_ref,
            "schema_version": revision.schema_version,
        },
        sort_keys=True,
        separators=(",", ":"),
    )


def decode(payload: str) -> Revision:
    values = json.loads(payload)
    values["bar"] = decode_bar(json.dumps(values["bar"]))
    values["available_at"] = datetime.fromisoformat(values["available_at"])
    if values["ingested_at"] is not None:
        values["ingested_at"] = datetime.fromisoformat(values["ingested_at"])
    return Revision(**values)


class RevisionStore:
    """Dedicated SQLite store. Callers supply parent-before-child batches.

    Existing foreign databases are inspected read-only and rejected. Repeated exact
    payloads are idempotent; conflicts reject the entire transaction. No update/delete
    API is exposed. This is not protection from an external SQLite editor.
    """

    def __init__(self, path: Path, *, readonly: bool = False):
        path = Path(path).resolve()
        if path.exists():
            probe = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            try:
                if probe.execute("PRAGMA application_id").fetchone()[0] != APPLICATION_ID:
                    raise ContractError("existing database is not an AQL revision store")
            finally:
                probe.close()
        if readonly:
            self.connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            return
        self.connection = sqlite3.connect(path)
        self.connection.execute(f"PRAGMA application_id = {APPLICATION_ID}")
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS aql_revisions_v1 (version_id TEXT PRIMARY KEY, "
            "venue TEXT NOT NULL, symbol TEXT NOT NULL, timeframe INTEGER NOT NULL, "
            "event TEXT NOT NULL, source TEXT NOT NULL, revision INTEGER NOT NULL, "
            "payload TEXT NOT NULL, UNIQUE(venue,symbol,timeframe,event,source,revision))"
        )
        self.connection.commit()

    def close(self) -> None:
        self.connection.close()

    def append(self, revisions: list[Revision]) -> int:
        inserted = 0
        with self.connection:
            for revision in revisions:
                if not isinstance(revision, Revision):
                    raise ContractError("only validated Revision objects may be appended")
                payload = encode(revision)
                existing = self.connection.execute(
                    "SELECT payload FROM aql_revisions_v1 WHERE version_id=?",
                    (revision.version_id,),
                ).fetchone()
                if existing is not None:
                    if existing[0] != payload:
                        raise ContractError("version_id conflict; no overwrite allowed")
                    continue
                if revision.parent_version_id is not None:
                    parent = self.connection.execute(
                        "SELECT payload FROM aql_revisions_v1 WHERE version_id=?",
                        (revision.parent_version_id,),
                    ).fetchone()
                    if parent is None:
                        raise ContractError("parent revision must already exist")
                    previous = decode(parent[0])
                    if (
                        previous.identity != revision.identity
                        or previous.revision_number + 1 != revision.revision_number
                    ):
                        raise ContractError(
                            "parent must be the previous revision of the same source"
                        )
                    if revision.available_at < previous.available_at:
                        raise ContractError("revision availability cannot move backwards")
                try:
                    self.connection.execute(
                        "INSERT INTO aql_revisions_v1 VALUES(?,?,?,?,?,?,?,?)",
                        (
                            revision.version_id,
                            *revision.identity,
                            revision.revision_number,
                            payload,
                        ),
                    )
                except sqlite3.IntegrityError as exc:
                    raise ContractError("revision identity conflict; no overwrite allowed") from exc
                inserted += 1
        return inserted

    def history(self) -> list[Revision]:
        """Return retained revisions for audit, without implying as-of visibility."""
        return [
            decode(row[0])
            for row in self.connection.execute(
                "SELECT payload FROM aql_revisions_v1 "
                "ORDER BY venue,symbol,timeframe,event,source,revision"
            )
        ]

    def latest(
        self, as_of: datetime, *, knowledge: str = "observed", cutoff: datetime | None = None
    ) -> list[Revision]:
        """Latest independently visible revision per source identity.

        observed requires every ancestor's own availability and declared ingestion;
        it is not certified custody or database acceptance-time evidence.
        source treats revisions as independent full snapshots and does not establish
        historically observed lineage. Known ingestion remains conservatively gated;
        unknown ingestion is allowed only for explicit source replay.
        """
        utc_time(as_of)
        cutoff = as_of if cutoff is None else cutoff
        utc_time(cutoff)
        if knowledge not in KNOWLEDGE_POLICIES:
            raise ContractError("unsupported knowledge policy")
        revisions = self.history()
        by_id = {revision.version_id: revision for revision in revisions}

        def own_visibility(revision: Revision) -> bool:
            close = revision.bar.event_time + timedelta(seconds=revision.bar.timeframe_seconds)
            if revision.available_at > as_of or close > cutoff:
                return False
            if revision.ingested_at is None:
                return knowledge == "source"
            return revision.ingested_at <= as_of

        def visible(revision: Revision) -> bool:
            if not own_visibility(revision):
                return False
            if knowledge == "source":
                # Explicit source replay treats each revision as a full snapshot.
                # It does not assert that its lineage was historically observed.
                return True
            visited = {revision.version_id}
            parent_id = revision.parent_version_id
            while parent_id is not None:
                parent = by_id.get(parent_id)
                if parent is None or parent_id in visited or not own_visibility(parent):
                    return False
                visited.add(parent_id)
                parent_id = parent.parent_version_id
            return True

        latest = {}
        for revision in revisions:
            if not visible(revision):
                continue
            previous = latest.get(revision.identity)
            if previous is None or revision.revision_number > previous.revision_number:
                latest[revision.identity] = revision
        return list(latest.values())
