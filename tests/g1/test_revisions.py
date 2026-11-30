import sqlite3
import tempfile
import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from aql.contracts import Bar, ContractError
from aql.revisions import Revision, RevisionStore


def first(source="synthetic"):
    bar = Bar(
        "SYNTH",
        "fixture",
        60,
        datetime(2026, 1, 1, tzinfo=UTC),
        datetime(2026, 1, 1, 0, 1, tzinfo=UTC),
        Decimal("10"),
        Decimal("12"),
        Decimal("9"),
        Decimal("11"),
        Decimal("2"),
        source,
        "base",
    )
    return Revision(
        bar,
        1,
        str(uuid4()),
        bar.available_at,
        bar.available_at + timedelta(seconds=10),
        "synthetic",
        "fixture:one",
    )


def second(parent):
    return replace(
        parent,
        bar=replace(parent.bar, volume=Decimal("3")),
        revision_number=2,
        version_id=str(uuid4()),
        parent_version_id=parent.version_id,
        available_at=parent.available_at + timedelta(minutes=5),
        ingested_at=parent.available_at + timedelta(minutes=6),
        source_ref="fixture:two",
    )


class RevisionTests(unittest.TestCase):
    def test_contract_invalid_fields(self):
        item = first()
        for change in (
            {"version_id": "bad"},
            {"version_id": None},
            {"revision_number": True},
            {"revision_number": 0},
            {"revision_number": 2},
            {"parent_version_id": item.version_id},
            {"available_at": datetime(2026, 1, 1)},
            {"available_at": item.bar.event_time},
            {"ingested_at": item.bar.event_time},
            {"source_ref": ""},
            {"evidence_kind": "certified"},
            {"schema_version": "other"},
        ):
            with self.subTest(change=change), self.assertRaises(ContractError):
                replace(item, **change)

    def test_independent_revision_availability_and_ingestion(self):
        with tempfile.TemporaryDirectory() as directory:
            store = RevisionStore(Path(directory) / "revisions.sqlite3")
            try:
                one = first()
                two = second(one)
                self.assertEqual(store.append([one, two]), 2)
                self.assertEqual(store.append([one, two]), 0)
                self.assertEqual(store.latest(one.ingested_at), [one])
                self.assertEqual(store.latest(two.available_at), [one])
                self.assertEqual(store.latest(two.ingested_at), [two])
                self.assertEqual(store.latest(two.ingested_at, cutoff=one.bar.event_time), [])
                self.assertEqual(store.history(), [one, two])
            finally:
                store.close()

    def test_missing_ingestion_defaults_closed_and_source_is_explicit(self):
        with tempfile.TemporaryDirectory() as directory:
            store = RevisionStore(Path(directory) / "revisions.sqlite3")
            try:
                one = replace(first(), ingested_at=None)
                two = replace(second(one), ingested_at=None)
                store.append([one, two])
                self.assertEqual(store.latest(two.available_at), [])
                self.assertEqual(store.latest(one.available_at, knowledge="source"), [one])
                self.assertEqual(store.latest(two.available_at, knowledge="source"), [two])
                with self.assertRaises(ContractError):
                    store.latest(two.available_at, knowledge="auto")
            finally:
                store.close()

    def test_source_isolation_parent_and_transaction_rollback(self):
        with tempfile.TemporaryDirectory() as directory:
            store = RevisionStore(Path(directory) / "revisions.sqlite3")
            try:
                one = first()
                other = first("other")
                store.append([one, other])
                self.assertEqual(len(store.latest(one.ingested_at)), 2)
                wrong = replace(second(one), parent_version_id=other.version_id)
                with self.assertRaises(ContractError):
                    store.append([wrong])
                two = second(one)
                conflict = replace(one, source_ref="different")
                with self.assertRaises(ContractError):
                    store.append([two, conflict])
                self.assertEqual(len(store.history()), 2)
                duplicate_number = replace(one, version_id=str(uuid4()))
                with self.assertRaises(ContractError):
                    store.append([duplicate_number])
                orphan = replace(second(one), parent_version_id=str(uuid4()))
                with self.assertRaises(ContractError):
                    store.append([orphan])
            finally:
                store.close()

    def test_foreign_database_and_readonly(self):
        with tempfile.TemporaryDirectory() as directory:
            foreign = Path(directory) / "foreign.sqlite3"
            con = sqlite3.connect(foreign)
            con.execute("CREATE TABLE keep (v TEXT)")
            con.commit()
            con.close()
            original = foreign.read_bytes()
            with self.assertRaises(ContractError):
                RevisionStore(foreign)
            self.assertEqual(foreign.read_bytes(), original)
            path = Path(directory) / "new.sqlite3"
            store = RevisionStore(path)
            one = first()
            store.append([one])
            store.close()
            original = path.read_bytes()
            store = RevisionStore(path, readonly=True)
            try:
                self.assertEqual(store.latest(one.ingested_at), [one])
                with self.assertRaises(sqlite3.OperationalError):
                    store.append([second(one)])
            finally:
                store.close()
            self.assertEqual(path.read_bytes(), original)

    def test_observed_requires_late_or_unknown_parent(self):
        for ingestion in (None, datetime(2026, 1, 1, 3, tzinfo=UTC)):
            with self.subTest(ingestion=ingestion), tempfile.TemporaryDirectory() as directory:
                store = RevisionStore(Path(directory) / "revisions.sqlite3")
                try:
                    one = replace(first(), ingested_at=ingestion)
                    two = second(one)
                    store.append([one, two])
                    instant = two.ingested_at + timedelta(minutes=1)
                    self.assertEqual(store.latest(instant), [])
                    # Source policy is explicit independent full-snapshot replay.
                    self.assertEqual(store.latest(instant, knowledge="source"), [two])
                    if ingestion is not None:
                        self.assertEqual(store.latest(ingestion), [two])
                finally:
                    store.close()

    def test_multigeneration_unknown_ancestor_blocks_observed(self):
        with tempfile.TemporaryDirectory() as directory:
            store = RevisionStore(Path(directory) / "revisions.sqlite3")
            try:
                one = replace(first(), ingested_at=None)
                two = second(one)
                three = replace(second(two), revision_number=3)
                store.append([one, two, three])
                self.assertEqual(store.latest(three.ingested_at), [])
                self.assertEqual(store.latest(three.ingested_at, knowledge="source"), [three])
                self.assertEqual(store.history(), [one, two, three])
            finally:
                store.close()

    def test_future_revision_does_not_hide_visible_earlier_revision(self):
        with tempfile.TemporaryDirectory() as directory:
            store = RevisionStore(Path(directory) / "revisions.sqlite3")
            try:
                one = first()
                two = second(one)
                three = replace(second(two), revision_number=3)
                store.append([one, two, three])
                self.assertEqual(store.latest(one.ingested_at), [one])
                self.assertEqual(store.latest(two.ingested_at), [two])
                self.assertEqual(store.latest(three.ingested_at), [three])
            finally:
                store.close()
