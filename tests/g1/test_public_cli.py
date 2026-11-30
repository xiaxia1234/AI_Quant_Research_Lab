"""CLI tests patch the public fetch boundary; no test performs HTTP."""

import hashlib
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

from aql.__main__ import main
from aql.data import read_csv
from aql.errors import PublicSourceError
from aql.public_data import parse_klines


def batch():
    start = 1767225600000
    raw = json.dumps(
        [[start, "100", "103", "99", "102", "4", start + 59999, "402", 3, "2", "201", "0"]]
    )
    return parse_klines(
        raw.encode(),
        "BTCUSDT",
        "1m",
        received_at=datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=1),
        closed_before=datetime(2026, 1, 1, tzinfo=UTC) + timedelta(days=1),
    )


class PublicCLITests(unittest.TestCase):
    def invoke(self, *arguments, mode="paper"):
        out = io.StringIO()
        error = io.StringIO()
        with (
            patch.object(os, "environ", dict(os.environ, AQL_MODE=mode)),
            redirect_stdout(out),
            redirect_stderr(error),
        ):
            code = main(list(map(str, arguments)))
        return code, out.getvalue(), error.getvalue()

    def test_public_fetch_metadata_and_normalized_csv_roundtrip(self):
        data = batch()
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "new.csv"
            with patch("aql.public_data.fetch_klines", return_value=data) as fetch:
                code, out, error = self.invoke(
                    "public-fetch",
                    "--symbol",
                    "BTCUSDT",
                    "--interval",
                    "1m",
                    "--limit",
                    "1",
                    "--timeout",
                    "5",
                    "--output-csv",
                    path,
                )
            self.assertEqual(code, 0, error)
            fetch.assert_called_once_with(
                "BTCUSDT", "1m", start_ms=None, end_ms=None, limit=1, timeout=5
            )
            result = json.loads(out)
            self.assertEqual(result["raw_sha256"], data.raw_sha256)
            self.assertEqual(result["received_at"], data.received_at.isoformat())
            self.assertEqual(result["request_url"], data.request_url)
            self.assertEqual(result["availability_basis"], data.availability_basis)
            self.assertEqual(result["closure_basis"], "external_cutoff_assertion_unverified")
            self.assertIsNone(result["request_started_at"])
            self.assertEqual(result["snapshot_cutoff"], data.snapshot_cutoff.isoformat())
            self.assertEqual(result["csv_sha256"], hashlib.sha256(path.read_bytes()).hexdigest())
            with path.open(encoding="utf-8", newline="") as stream:
                normalized = read_csv(stream)
            self.assertEqual(normalized.issues, [])
            self.assertEqual(tuple(normalized.bars), data.bars)
            self.assertEqual(normalized.bars[0].available_at, data.received_at)

    def test_configuration_checked_before_any_fetch(self):
        with patch("aql.public_data.fetch_klines") as fetch:
            code, _, error = self.invoke(
                "public-fetch", "--symbol", "BTCUSDT", "--interval", "1m", mode="live"
            )
        self.assertEqual(code, 2)
        self.assertEqual(json.loads(error)["code"], "configuration_invalid")
        fetch.assert_not_called()

    def test_existing_output_does_not_fetch_or_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "existing.csv"
            path.write_bytes(b"retain")
            with patch("aql.public_data.fetch_klines") as fetch:
                code, _, error = self.invoke(
                    "public-fetch", "--symbol", "BTCUSDT", "--interval", "1m", "--output-csv", path
                )
            self.assertEqual(code, 2, error)
            self.assertEqual(path.read_bytes(), b"retain")
            fetch.assert_not_called()

    def test_output_race_still_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "raced.csv"

            def fetched(*args, **kwargs):
                path.write_bytes(b"other-writer")
                return batch()

            with patch("aql.public_data.fetch_klines", side_effect=fetched):
                code, _, error = self.invoke(
                    "public-fetch", "--symbol", "BTCUSDT", "--interval", "1m", "--output-csv", path
                )
            self.assertEqual(code, 2, error)
            self.assertEqual(path.read_bytes(), b"other-writer")

    def test_public_failure_uses_fixed_error_and_no_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unused.csv"
            with patch("aql.public_data.fetch_klines", side_effect=PublicSourceError("raw-secret")):
                code, _, error = self.invoke(
                    "public-fetch", "--symbol", "BTCUSDT", "--interval", "1m", "--output-csv", path
                )
            self.assertEqual(code, 2)
            self.assertEqual(json.loads(error)["code"], "public_source_failed")
            self.assertNotIn("raw-secret", error)
            self.assertFalse(path.exists())

    def test_without_output_only_prints_json(self):
        with patch("aql.public_data.fetch_klines", return_value=batch()):
            code, out, error = self.invoke(
                "public-fetch", "--symbol", "BTCUSDT", "--interval", "1m"
            )
        self.assertEqual(code, 0, error)
        result = json.loads(out)
        self.assertFalse(result["output_csv_created"])
        self.assertIsNone(result["csv_sha256"])
