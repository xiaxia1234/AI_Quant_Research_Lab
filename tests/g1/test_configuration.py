import json
import sqlite3
import tempfile
import unittest
from pathlib import Path

from aql.configuration import MAX_CONFIG_BYTES, load_settings
from aql.errors import ConfigurationError, ErrorCode, PublicSourceError, public_error


class ConfigurationTests(unittest.TestCase):
    def test_default_and_file_environment_precedence(self):
        self.assertEqual(load_settings(None, {}).mode, "paper")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            path.write_text(json.dumps({"mode": "paper", "log_level": "DEBUG"}))
            self.assertEqual(load_settings(path, {}).log_level, "DEBUG")
            self.assertEqual(load_settings(path, {"AQL_LOG_LEVEL": "WARNING"}).log_level, "WARNING")
            with self.assertRaises(ConfigurationError):
                load_settings(path, {"AQL_MODE": "live"})

    def test_invalid_files_and_types_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.json"
            cases = [
                '{"mode":"paper","mode":"live"}',
                "[]",
                '{"secret":"value"}',
                '{"log_level":null}',
                '{"mode":true}',
                '{"log_level":["INFO"]}',
                '{"mode":"live"}',
                '{"log_level":"TRACE"}',
                "{broken",
                " " * (MAX_CONFIG_BYTES + 1),
            ]
            for contents in cases:
                with self.subTest(contents=contents[:60]):
                    path.write_text(contents)
                    with self.assertRaises(ConfigurationError):
                        load_settings(path, {})
            path.write_bytes(b"\xff\xfe")
            with self.assertRaises(ConfigurationError):
                load_settings(path, {})
            with self.assertRaises(ConfigurationError):
                load_settings(path.with_name("missing.json"), {})

    def test_safe_error_categories_never_echo_exception_payload(self):
        secret = "sensitive-input-do-not-echo"
        for error, expected in [
            (ConfigurationError(secret), ErrorCode.CONFIGURATION),
            (ValueError(secret), ErrorCode.DATA),
            (sqlite3.DatabaseError(secret), ErrorCode.STORAGE),
            (PublicSourceError(secret), ErrorCode.SOURCE),
            (RuntimeError(secret), ErrorCode.INTERNAL),
        ]:
            with self.subTest(expected=expected):
                result = public_error(error)
                self.assertEqual(result["code"], expected.value)
                self.assertNotIn(secret, json.dumps(result))
