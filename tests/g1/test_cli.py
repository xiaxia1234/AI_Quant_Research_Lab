import hashlib
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_bars.csv"
ASOF = "2026-01-01T00:03:00Z"


class CLITests(unittest.TestCase):
    def invoke(self, *arguments):
        return subprocess.run(
            [sys.executable, "-m", "aql", *map(str, arguments)],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_validate_hash(self):
        result = self.invoke("validate", "--csv", FIXTURE, "--as-of", ASOF)
        self.assertEqual(result.returncode, 0, result.stderr)
        output = json.loads(result.stdout)
        self.assertEqual(output["dataset_sha256"], hashlib.sha256(FIXTURE.read_bytes()).hexdigest())
        self.assertEqual(output["accepted"], 2)

    def test_import_query_asof_and_idempotency(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "new.sqlite3"
            args = ("import", "--csv", FIXTURE, "--db", db, "--as-of", ASOF)
            first = self.invoke(*args)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(json.loads(first.stdout)["inserted"], 2)
            self.assertEqual(json.loads(self.invoke(*args).stdout)["inserted"], 0)
            original = db.read_bytes()
            query = self.invoke("query", "--db", db, "--as-of", "2026-01-01T00:01:05Z")
            self.assertEqual(query.returncode, 0, query.stderr)
            self.assertEqual(json.loads(query.stdout)["bars"], [])
            query = self.invoke("query", "--db", db, "--as-of", "2026-01-01T00:01:06Z")
            self.assertEqual(len(json.loads(query.stdout)["bars"]), 1)
            self.assertEqual(db.read_bytes(), original)

    def test_dirty_and_duplicate_rejected_without_db(self):
        for change in ("duplicate", "invalid"):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as temp:
                csv = Path(temp) / "input.csv"
                data = FIXTURE.read_text()
                if change == "duplicate":
                    data += data.splitlines()[1] + "\n"
                else:
                    data = data.replace(",10,12,9,11,", ",NaN,12,9,11,")
                csv.write_text(data)
                db = Path(temp) / "new.sqlite3"
                result = self.invoke("import", "--csv", csv, "--db", db, "--as-of", ASOF)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(json.loads(result.stdout)["status"], "invalid")
                self.assertFalse(db.exists())

    def test_foreign_database_not_changed(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "foreign.sqlite3"
            con = sqlite3.connect(db)
            con.execute("CREATE TABLE foreign_data (value TEXT)")
            con.commit()
            con.close()
            original = db.read_bytes()
            result = self.invoke("import", "--csv", FIXTURE, "--db", db, "--as-of", ASOF)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(db.read_bytes(), original)

    def test_conflict_retains_original_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "aql.sqlite3"
            first = self.invoke("import", "--csv", FIXTURE, "--db", db, "--as-of", ASOF)
            self.assertEqual(first.returncode, 0)
            csv = Path(temp) / "conflict.csv"
            csv.write_text(FIXTURE.read_text().replace(",10,12,9,11,2,", ",10,12,9,11,9,"))
            result = self.invoke("import", "--csv", csv, "--db", db, "--as-of", ASOF)
            self.assertEqual(result.returncode, 2)
            query = self.invoke("query", "--db", db, "--as-of", ASOF)
            self.assertEqual(json.loads(query.stdout)["bars"][0]["volume"], "2")

    def test_missing_db_and_explicit_asof(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "absent.sqlite3"
            result = self.invoke("query", "--db", db, "--as-of", ASOF)
            self.assertEqual(result.returncode, 2)
            self.assertFalse(db.exists())
        result = self.invoke("validate", "--csv", FIXTURE)
        self.assertNotEqual(result.returncode, 0)

    def test_unknown_ingestion_requires_explicit_source_assumption(self):
        with tempfile.TemporaryDirectory() as temp:
            csv = Path(temp) / "old.csv"
            csv.write_text(
                FIXTURE.read_text()
                .replace("2026-01-01T00:01:06Z", "")
                .replace("2026-01-01T00:02:06Z", "")
            )
            args = ("validate", "--csv", csv, "--as-of", ASOF)
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)["code"], "unknown_ingestion")
            result = self.invoke(*args, "--knowledge", "source")
            self.assertEqual(result.returncode, 0)
            self.assertTrue(json.loads(result.stdout)["source_replay_assumption"])
