"""Public HTTP behavior is simulated; CI never connects to the exchange."""

import io
import json
import unittest
import urllib.error
from datetime import UTC, datetime, timedelta
from unittest.mock import patch

from aql.data import read_csv
from aql.errors import PublicSourceError
from aql.public_data import (
    MAX_BYTES,
    NoRedirect,
    encode_public_csv,
    fetch_klines,
    parse_klines,
    request_url,
)

STAMP = datetime(2026, 1, 1, tzinfo=UTC)
MILLI = 1767225600000


def row(offset=0):
    opened = MILLI + offset * 60000
    return [opened, "100", "103", "99", "102", "4", opened + 59999, "402", 3, "2", "201", "0"]


class Response(io.BytesIO):
    status = 200

    def geturl(self):
        return request_url("BTCUSDT", "1m", limit=2)


class PublicDataTests(unittest.TestCase):
    def test_valid_payload_observed_availability_and_csv_roundtrip(self):
        observed = STAMP + timedelta(days=1)
        raw = json.dumps([row(), row(1)]).encode()
        result = parse_klines(raw, "BTCUSDT", "1m", received_at=observed, closed_before=observed)
        self.assertEqual(len(result.bars), 2)
        self.assertEqual(result.bars[0].available_at, observed)
        self.assertEqual(result.bars[0].ingested_at, observed)
        self.assertIsNone(result.bars[0].record_created_at)
        self.assertEqual(result.bars[0].volume_unit, "base")
        self.assertEqual(result.raw_payload, raw)
        self.assertIn("no_historical_publication_proof", result.availability_basis)
        loaded = read_csv(io.StringIO(encode_public_csv(result)))
        self.assertEqual(loaded.issues, [])
        self.assertEqual(tuple(loaded.bars), result.bars)

    def test_open_tail_is_explicitly_excluded(self):
        result = parse_klines(
            json.dumps([row(), row(1)]).encode(),
            "BTCUSDT",
            "1m",
            received_at=STAMP + timedelta(seconds=90),
            closed_before=STAMP + timedelta(seconds=90),
        )
        self.assertEqual(len(result.bars), 1)
        self.assertEqual(result.issues, ("unclosed_bar_excluded",))

    def test_gap_duplicate_invalid_and_bad_close_fields_fail_closed(self):
        invalid = row()
        invalid[2] = "NaN"
        bad_close = row()
        bad_close[6] += 1
        variants = [
            [row(), row(2)],
            [row(), row()],
            [row(1), row()],
            [invalid],
            [bad_close],
            {"code": -1},
        ]
        for payload in variants:
            with self.subTest(payload=payload), self.assertRaises(PublicSourceError):
                parse_klines(
                    json.dumps(payload).encode(),
                    "BTCUSDT",
                    "1m",
                    received_at=STAMP + timedelta(days=1),
                    closed_before=STAMP + timedelta(days=1),
                )

    def test_invalid_request_cannot_select_other_routes_or_auth(self):
        for symbol, interval, limit in [
            ("../order", "1m", 2),
            ("BTCUSDT", "1M", 2),
            ("BTCUSDT", "1m", 1001),
        ]:
            with self.subTest(symbol=symbol), self.assertRaises(PublicSourceError):
                request_url(symbol, interval, limit=limit)
        with self.assertRaises(PublicSourceError):
            fetch_klines("BTCUSDT", "1m", timeout=float("inf"))
        with self.assertRaises(PublicSourceError):
            request_url("BTCUSDT", "1m", start_ms=2, end_ms=1)

    def test_redirect_is_rejected(self):
        with self.assertRaises(PublicSourceError):
            NoRedirect().redirect_request(None, None, 302, "x", {}, "https://example.com")

    def test_fetch_is_one_read_only_request_with_no_api_credentials(self):
        payload = json.dumps([row(), row(1)]).encode()
        with patch("aql.public_data.urllib.request.build_opener") as build:
            build.return_value.open.return_value = Response(payload)
            result = fetch_klines("BTCUSDT", "1m", limit=2)
            request = build.return_value.open.call_args.args[0]
            self.assertEqual(request.get_method(), "GET")
            self.assertNotIn("X-mbx-apikey", request.headers)
            self.assertEqual(build.return_value.open.call_count, 1)
            self.assertEqual(len(result.bars), 2)

    def test_network_error_is_fixed_without_echoing_server_body(self):
        with patch("aql.public_data.urllib.request.build_opener") as build:
            build.return_value.open.side_effect = urllib.error.URLError("private-error")
            with self.assertRaises(PublicSourceError) as caught:
                fetch_klines("BTCUSDT", "1m")
            self.assertNotIn("private-error", str(caught.exception))
            self.assertEqual(build.return_value.open.call_count, 1)

    def test_oversized_payload_is_rejected(self):
        with self.assertRaises(PublicSourceError):
            parse_klines(
                b"x" * (MAX_BYTES + 1), "BTCUSDT", "1m", received_at=STAMP, closed_before=STAMP
            )

    def test_cross_close_response_never_assumes_completed_source_snapshot(self):
        started = STAMP + timedelta(seconds=59, milliseconds=900)
        received = STAMP + timedelta(seconds=60, milliseconds=100)
        result = parse_klines(
            json.dumps([row()]).encode(),
            "BTCUSDT",
            "1m",
            received_at=received,
            closed_before=started,
            request_started_at=started,
        )
        self.assertEqual(result.bars, ())
        self.assertEqual(result.issues, ("unclosed_bar_excluded",))
        self.assertEqual(result.snapshot_cutoff, started)
        self.assertIn("request_start_conservative", result.closure_basis)

    def test_response_cannot_be_observed_before_request_started(self):
        with self.assertRaises(PublicSourceError):
            parse_klines(
                json.dumps([row()]).encode(),
                "BTCUSDT",
                "1m",
                received_at=STAMP,
                closed_before=STAMP,
                request_started_at=STAMP + timedelta(seconds=1),
            )

    def test_pure_parse_requires_explicit_unverified_snapshot_assertion(self):
        with self.assertRaises(TypeError):
            parse_klines(b"[]", "BTCUSDT", "1m", received_at=STAMP)
        result = parse_klines(b"[]", "BTCUSDT", "1m", received_at=STAMP, closed_before=STAMP)
        self.assertEqual(result.closure_basis, "external_cutoff_assertion_unverified")
