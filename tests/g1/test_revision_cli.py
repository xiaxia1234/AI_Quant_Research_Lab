import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from aql.contracts import Bar
from aql.revisions import Revision, encode


def versions():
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
        "synthetic",
        "base",
    )
    one = Revision(
        bar,
        1,
        str(uuid4()),
        bar.available_at,
        bar.available_at + timedelta(seconds=10),
        "synthetic",
        "fixture:one",
    )
    two = replace(
        one,
        revision_number=2,
        version_id=str(uuid4()),
        parent_version_id=one.version_id,
        bar=replace(bar, volume=Decimal("3")),
        available_at=bar.available_at + timedelta(hours=1),
        ingested_at=bar.available_at + timedelta(hours=1, seconds=10),
    )
    return one, two


class RevisionCLITests(unittest.TestCase):
    ASOF = "2026-01-01T00:10:00Z"

    def invoke(self, *args, environment=None):
        env = dict(os.environ)
        env.pop("AQL_MODE", None)
        env.pop("AQL_LOG_LEVEL", None)
        if environment:
            env.update(environment)
        return subprocess.run(
            [sys.executable, "-m", "aql", *map(str, args)],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    def write(self, path, revisions):
        path.write_text("\n".join(encode(item) for item in revisions) + "\n", encoding="utf-8")

    def test_import_keeps_future_idempotent_query_and_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            csv = Path(directory) / "revisions.jsonl"
            db = Path(directory) / "revisions.sqlite3"
            one, two = versions()
            self.write(csv, [two, one])
            args = ("revision-import", "--jsonl", csv, "--db", db, "--as-of", self.ASOF)
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            data = json.loads(result.stdout)
            self.assertEqual(data["dataset_sha256"], hashlib.sha256(csv.read_bytes()).hexdigest())
            self.assertEqual(
                (data["inserted"], data["future_count"], data["stored_count"]), (2, 1, 2)
            )
            self.assertEqual(data["import_policy"], "retain_all_validated_revisions")
            self.assertEqual(json.loads(self.invoke(*args).stdout)["inserted"], 0)
            original = db.read_bytes()
            result = self.invoke("revision-query", "--db", db, "--as-of", self.ASOF)
            self.assertEqual(
                json.loads(result.stdout)["revisions"][0]["version_id"], one.version_id
            )
            late = self.invoke("revision-query", "--db", db, "--as-of", two.ingested_at.isoformat())
            self.assertEqual(json.loads(late.stdout)["revisions"][0]["version_id"], two.version_id)
            audit = self.invoke("revision-history", "--db", db, "--as-of", self.ASOF)
            data = json.loads(audit.stdout)
            self.assertEqual(data["view"], "full_audit_not_asof")
            self.assertEqual(data["count"], 2)
            self.assertEqual(sum(item["selected_as_of"] for item in data["revisions"]), 1)
            self.assertEqual(db.read_bytes(), original)

    def test_complete_validation_prevents_creation_or_partial_update(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.jsonl"
            db = Path(directory) / "new.sqlite3"
            one, _ = versions()
            self.write(path, [one])
            path.write_text(path.read_text() + "not-json\n")
            result = self.invoke(
                "revision-import", "--jsonl", path, "--db", db, "--as-of", self.ASOF
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse(db.exists())
            self.assertNotIn("not-json", result.stderr)

    def test_preflight_parent_and_conflict_preserve_store_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.jsonl"
            db = Path(directory) / "new.sqlite3"
            one, two = versions()
            self.write(path, [two])
            args = ("revision-import", "--jsonl", path, "--db", db, "--as-of", self.ASOF)
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stderr)["detail_code"], "missing_parent")
            self.assertFalse(db.exists())
            self.write(path, [one])
            self.assertEqual(self.invoke(*args).returncode, 0)
            original = db.read_bytes()
            other = replace(one, version_id=str(uuid4()), bar=replace(one.bar, source="another"))
            self.write(path, [other, replace(one, source_ref="conflict")])
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(db.read_bytes(), original)

    def test_observed_ancestors_and_source_assumption(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.jsonl"
            db = Path(directory) / "new.sqlite3"
            one, two = versions()
            one = replace(one, ingested_at=None)
            self.write(path, [one, two])
            args = (
                "revision-import",
                "--jsonl",
                path,
                "--db",
                db,
                "--as-of",
                two.ingested_at.isoformat(),
            )
            self.assertEqual(self.invoke(*args).returncode, 2)
            self.assertFalse(db.exists())
            result = self.invoke(*args, "--knowledge", "source")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(result.stdout)["source_replay_assumption"])
            query = self.invoke(
                "revision-query", "--db", db, "--as-of", two.ingested_at.isoformat()
            )
            self.assertEqual(json.loads(query.stdout)["count"], 0)

    def test_readonly_missing_database_and_foreign_database(self):
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "missing.sqlite3"
            result = self.invoke("revision-query", "--db", db, "--as-of", self.ASOF)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(db.exists())
            db.write_bytes(b"FOREIGN FIXTURE BYTES")
            original = db.read_bytes()
            result = self.invoke("revision-history", "--db", db, "--as-of", self.ASOF)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(db.read_bytes(), original)

    def test_configuration_and_live_environment_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "settings.json"
            config.write_text('{"mode":"live"}')
            result = self.invoke(
                "--config",
                config,
                "revision-query",
                "--db",
                Path(directory) / "db",
                "--as-of",
                self.ASOF,
            )
            self.assertEqual(result.returncode, 2)
            result = self.invoke(
                "revision-query",
                "--db",
                Path(directory) / "db",
                "--as-of",
                self.ASOF,
                environment={"AQL_MODE": "live"},
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse((Path(directory) / "db").exists())

    def test_duplicate_json_keys_empty_and_missing_asof(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.jsonl"
            db = Path(directory) / "new.sqlite3"
            args = ("revision-import", "--jsonl", path, "--db", db, "--as-of", self.ASOF)
            for text in ('{"version_id":"one","version_id":"two"}', "\n"):
                path.write_text(text)
                self.assertEqual(self.invoke(*args).returncode, 2)
                self.assertFalse(db.exists())
            self.assertEqual(self.invoke("revision-query", "--db", db).returncode, 2)

    def test_valid_configuration_and_bad_decimal_public_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory) / "settings.json"
            config.write_text('{"mode":"paper","log_level":"INFO"}')
            path = Path(directory) / "input.jsonl"
            db = Path(directory) / "new.sqlite3"
            one, _ = versions()
            self.write(path, [one])
            args = (
                "--config",
                config,
                "revision-import",
                "--jsonl",
                path,
                "--db",
                db,
                "--as-of",
                self.ASOF,
            )
            good = self.invoke(*args)
            self.assertEqual(good.returncode, 0, good.stderr)
            original = db.read_bytes()
            record = json.loads(encode(one))
            record["bar"]["volume"] = "untrusted-secret-DECIMAL"
            path.write_text(json.dumps(record))
            bad = self.invoke(*args)
            self.assertEqual(bad.returncode, 2)
            self.assertEqual(json.loads(bad.stderr)["code"], "data_invalid")
            self.assertNotIn("untrusted-secret", bad.stderr)
            self.assertEqual(db.read_bytes(), original)

    def test_missing_metadata_is_not_filled_with_defaults(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.jsonl"
            db = Path(directory) / "new.sqlite3"
            one, _ = versions()
            for layer, key in (
                ("revision", "schema_version"),
                ("bar", "closed"),
                ("bar", "ingested_at"),
            ):
                with self.subTest(layer=layer, key=key):
                    record = json.loads(encode(one))
                    del (record if layer == "revision" else record["bar"])[key]
                    path.write_text(json.dumps(record))
                    result = self.invoke(
                        "revision-import", "--jsonl", path, "--db", db, "--as-of", self.ASOF
                    )
                    self.assertEqual(result.returncode, 2)
                    self.assertEqual(
                        json.loads(result.stderr)["detail_code"], "missing_or_unknown_metadata"
                    )
                    self.assertFalse(db.exists())
