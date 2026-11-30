"""Verify archived bytes using a portable manifest; sources are optional on CI."""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def verify(root: Path = ROOT, sources: bool = False) -> int:
    with (root / "docs/migration/MIGRATION_MANIFEST.csv").open(
        encoding="utf-8-sig", newline=""
    ) as stream:
        rows = list(csv.DictReader(stream))
    listed = set()
    for row in rows:
        target = root / row["target_path"]
        if not target.resolve().is_relative_to(root.resolve()):
            raise ValueError("migration path escapes workspace")
        if row["target_path"] in listed:
            raise ValueError("duplicate migration target")
        listed.add(row["target_path"])
        if hashlib.sha256(target.read_bytes()).hexdigest().upper() != row["source_sha256"]:
            raise ValueError(f"archive hash mismatch: {row['target_path']}")
        if row["target_sha256"] != row["source_sha256"]:
            raise ValueError("recorded source/copy mismatch")
        if target.stat().st_size != int(row["bytes"]):
            raise ValueError("archive size mismatch")
        if sources:
            source = Path(row["source_path"])
            if hashlib.sha256(source.read_bytes()).hexdigest().upper() != row["source_sha256"]:
                raise ValueError(f"source changed: {row['source_file']}")
    actual = {
        path.relative_to(root).as_posix()
        for directory in ("sources", "handovers")
        for path in (root / "docs/migration" / directory).rglob("*")
        if path.is_file()
    }
    if actual != listed:
        raise ValueError("manifest coverage differs from archived files")
    return len(rows)


if __name__ == "__main__":
    print(f"Verified {verify(sources='--sources' in sys.argv)} migrated files")
