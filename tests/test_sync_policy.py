"""Sync failures must not gate local work or trigger unsafe Git commands."""

import importlib.util
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "sync_remote", Path(__file__).resolve().parents[1] / "ci/sync_remote.py"
)
SYNC = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(SYNC)


class SyncPolicyTests(unittest.TestCase):
    def runner(self, *, listing="base refs/heads/main", failure=None, divergent=False):
        calls = []

        def run(*args):
            calls.append(args)
            if args == ("rev-parse", "HEAD"):
                return "head"
            if args == ("branch", "--show-current"):
                return "codex/module"
            if args == ("rev-parse", "main"):
                return "base"
            if args[:2] == ("rev-parse", "--verify"):
                raise RuntimeError("no tracking branch")
            if args == ("remote", "get-url", "--push", "--all", "origin"):
                return SYNC.EXPECTED_ORIGIN
            if args == ("remote", "get-url", "origin"):
                return SYNC.EXPECTED_ORIGIN
            if args[0] == "rev-list":
                return "old-module new-module"
            if args[0] == "merge-base":
                if divergent:
                    raise RuntimeError("not ancestor")
                return ""
            if args[0] == "ls-remote":
                if failure:
                    raise RuntimeError(failure)
                return listing if "--heads" in args else "head refs/heads/codex/module"
            if args[0] == "push":
                return "ok"
            raise AssertionError(args)

        return run, calls

    def test_failed_upload_keeps_cumulative_commits_and_continues_local_work(self):
        runner, calls = self.runner(failure="Connection was reset")
        result = SYNC.synchronize(attempt=True, runner=runner)
        self.assertTrue(result["development_continues"])
        self.assertEqual(result["unconfirmed_commits"], ["old-module", "new-module"])
        self.assertEqual(result["error"], "Connection was reset")
        self.assertFalse(any(call[0] == "push" for call in calls))

    def test_divergence_stops_only_sync_without_rebase_merge_reset(self):
        runner, calls = self.runner(divergent=True)
        result = SYNC.synchronize(attempt=True, runner=runner)
        self.assertIn("incompatible", result["state"])
        self.assertTrue(result["development_continues"])
        self.assertFalse(any(call[0] in {"push", "merge", "reset", "rebase"} for call in calls))

    def test_cumulative_fast_forward_uses_one_normal_push_and_verifies_branch(self):
        runner, calls = self.runner()
        result = SYNC.synchronize(attempt=True, runner=runner)
        self.assertEqual(result["state"], "pushed_and_verified")
        self.assertEqual(result["unconfirmed_commits"], [])
        self.assertTrue(result["main_review_pending"])
        self.assertEqual(sum(call[0] == "push" for call in calls), 1)
        self.assertFalse(any("--force" in call for call in calls))

    def test_inventory_does_not_contact_remote(self):
        runner, calls = self.runner()
        result = SYNC.synchronize(runner=runner)
        self.assertEqual(result["state"], "local_inventory_only")
        self.assertFalse(any(call[0] in {"push", "ls-remote"} for call in calls))

    def test_inventory_prefers_last_known_branch_to_avoid_recounting_uploaded_history(self):
        fallback, calls = self.runner()

        def runner(*args):
            if args[:2] == ("rev-parse", "--verify"):
                return "known-uploaded"
            if args[0] == "rev-list":
                self.assertEqual(args[-1], "known-uploaded..head")
                return "new-module"
            return fallback(*args)

        result = SYNC.synchronize(runner=runner)
        self.assertEqual(result["unconfirmed_commits"], ["new-module"])
        self.assertIn("not fresh", result["comparison_base"])
        self.assertFalse(any(call[0] == "ls-remote" for call in calls))

    def test_unauthorized_or_multiple_push_urls_are_rejected_before_network(self):
        for urls in ("https://example.invalid/other.git", SYNC.EXPECTED_ORIGIN + "\nother"):
            with self.subTest(urls=urls):
                fallback, calls = self.runner()

                def runner(*args):
                    if args == ("remote", "get-url", "--push", "--all", "origin"):
                        return urls
                    return fallback(*args)

                result = SYNC.synchronize(attempt=True, runner=runner)
                self.assertEqual(result["state"], "sync_policy_rejected")
                self.assertTrue(result["development_continues"])
                self.assertFalse(any(call[0] in {"push", "ls-remote"} for call in calls))

    def test_push_failure_attempted_once_keeps_queue(self):
        fallback, calls = self.runner()
        pushes = []

        def runner(*args):
            if args[0] == "push":
                pushes.append(args)
                raise RuntimeError("simulated push connection reset")
            return fallback(*args)

        result = SYNC.synchronize(attempt=True, runner=runner)
        self.assertEqual(len(pushes), 1)
        self.assertEqual(pushes[0][-1], "head:refs/heads/codex/module")
        self.assertEqual(result["unconfirmed_commits"], ["old-module", "new-module"])
        self.assertIn("reset", result["error"])
        self.assertTrue(result["development_continues"])

    def test_successful_push_without_verification_is_not_reported_synced(self):
        fallback, calls = self.runner()

        def runner(*args):
            if args[0] == "ls-remote" and "--heads" not in args:
                return "another-sha refs/heads/codex/module"
            return fallback(*args)

        result = SYNC.synchronize(attempt=True, runner=runner)
        self.assertIn("verification_incomplete", result["state"])
        self.assertEqual(sum(call[0] == "push" for call in calls), 1)
        self.assertTrue(result["unconfirmed_commits"])

    def test_already_synced_never_pushes(self):
        runner, calls = self.runner(listing="base refs/heads/main\nhead refs/heads/codex/module")
        result = SYNC.synchronize(attempt=True, runner=runner)
        self.assertEqual(result["state"], "already_synced")
        self.assertFalse(any(call[0] == "push" for call in calls))
