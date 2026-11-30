"""Exercise archive verification failure paths with disposable fixtures."""
import csv
import hashlib
import importlib.util
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "migration_guard", Path(__file__).resolve().parents[1] / "ci/verify_migration.py"
)
GUARD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GUARD)


class MigrationGuardTests(unittest.TestCase):
    def fixture(self, root):
        directory = root / "docs/migration/sources"
        directory.mkdir(parents=True)
        target = directory / "source.md"
        target.write_bytes(b"original\r\n")
        digest = hashlib.sha256(target.read_bytes()).hexdigest().upper()
        row = {
            "target_path": "docs/migration/sources/source.md",
            "source_path": str(target),
            "source_sha256": digest,
            "target_sha256": digest,
            "bytes": target.stat().st_size,
        }
        manifest = root / "docs/migration/MIGRATION_MANIFEST.csv"
        with manifest.open("w", encoding="utf-8-sig", newline="") as output:
            writer = csv.DictWriter(output, fieldnames=list(row))
            writer.writeheader()
            writer.writerow(row)
        return target

    def test_exact_bytes_pass_and_line_ending_change_fails(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = self.fixture(root)
            self.assertEqual(GUARD.verify(root, sources=True), 1)
            target.write_bytes(b"original\n")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                GUARD.verify(root)

    def test_unlisted_archive_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = self.fixture(root)
            target.with_name("forgotten.md").write_bytes(b"missing row")
            with self.assertRaisesRegex(ValueError, "coverage"):
                GUARD.verify(root)
