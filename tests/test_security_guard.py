"""Regression for Git's quoted Unicode filenames and scanner fail-closed behavior."""
import importlib.util
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "guard", Path(__file__).resolve().parents[1] / "ci/check_sensitive_files.py"
)
GUARD = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GUARD)


class SecurityGuardTests(unittest.TestCase):
    def test_unicode_filenames_are_scanned_without_leaking_values(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(["git", "init", "-q", folder], check=True)
            name = "研究资料.txt"
            secret = "x" * 32
            (root / name).write_text("api_key=" + secret, encoding="utf-8")
            failures = GUARD.scan(root)
            self.assertTrue(any(name in failure for failure in failures))
            self.assertFalse(any(secret in failure for failure in failures))

    def test_ignore_rules_are_respected_and_policy_filename_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            subprocess.run(["git", "init", "-q", folder], check=True)
            (root / ".gitignore").write_text("cache/\n", encoding="utf-8")
            (root / "cache").mkdir()
            (root / "cache/.env").write_text("ignored", encoding="utf-8")
            (root / ".env").write_text("not-ignored", encoding="utf-8")
            self.assertEqual(len(GUARD.scan(root)), 1)

    def test_enumeration_error_is_not_reported_as_pass(self):
        with patch.object(GUARD, "tracked_paths", side_effect=OSError("fixture")):
            self.assertEqual(GUARD.main(), 2)
