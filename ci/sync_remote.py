"""One-shot optional Git sync. Sync errors never control the development task queue."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED_ORIGIN = "https://github.com/xiaxia1234/AI_Quant_Research_Lab.git"


def git(*args: str, root: Path = ROOT, timeout: int = 30) -> str:
    environment = dict(
        os.environ,
        GIT_TERMINAL_PROMPT="0",
        GCM_INTERACTIVE="never",
        GIT_TRACE="0",
        GIT_CURL_VERBOSE="0",
        GIT_TRACE_CURL="0",
    )
    result = subprocess.run(
        ["git", *args],
        cwd=root,
        env=environment,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return result.stdout.strip()


def synchronize(*, attempt: bool = False, runner=git) -> dict:
    """Check both refs and require fast-forward compatibility before one ordinary push."""
    head = runner("rev-parse", "HEAD")
    branch = runner("branch", "--show-current")
    local_main = runner("rev-parse", "main")
    if not branch:
        raise ValueError("detached HEAD cannot be synchronized")
    if runner("remote", "get-url", "origin") != EXPECTED_ORIGIN:
        raise ValueError("origin does not match authorized private repository")
    try:
        inventory_base = runner("rev-parse", "--verify", f"refs/remotes/origin/{branch}")
        inventory_label = "local remote-tracking branch (not fresh remote evidence)"
    except RuntimeError:
        inventory_base = local_main
        inventory_label = "local main (not fresh remote evidence)"
    result = {
        "observed_at": datetime.now(UTC).isoformat(),
        "branch": branch,
        "head": head,
        "development_continues": True,
        "push_attempts": 0,
        "ci": "not_checked",
        "comparison_base": inventory_label,
        "unconfirmed_commits": runner("rev-list", "--reverse", f"{inventory_base}..{head}").split(),
        "state": "local_inventory_only",
    }
    if not attempt:
        return result
    try:
        push_urls = runner("remote", "get-url", "--push", "--all", "origin").splitlines()
        if push_urls != [EXPECTED_ORIGIN]:
            result.update(state="sync_policy_rejected", error="unauthorized or multiple push URLs")
            return result
        listing = runner(
            "ls-remote", "--heads", "origin", "refs/heads/main", f"refs/heads/{branch}"
        )
        refs = dict((line.split()[1], line.split()[0]) for line in listing.splitlines() if line)
        remote_main = refs.get("refs/heads/main")
        target = refs.get(f"refs/heads/{branch}")
        result.update(remote_main=remote_main, remote_branch=target)
        if not remote_main:
            result["state"] = "remote_main_missing_sync_stopped"
            return result
        # Unknown remote objects or non-ancestor refs stop this sync; never fetch/merge/reset.
        for sha in {remote_main, target} - {None}:
            try:
                runner("merge-base", "--is-ancestor", sha, head)
            except RuntimeError:
                result["state"] = "remote_history_incompatible_sync_stopped"
                return result
        base = target or remote_main
        pending = runner("rev-list", "--reverse", f"{base}..{head}").split()
        result.update(unconfirmed_commits=pending, comparison_base=base)
        if target == head:
            result["state"] = "already_synced"
        else:
            result["push_attempts"] = 1
            result["push_output"] = runner("push", "origin", f"{head}:refs/heads/{branch}")
            verify = runner("ls-remote", "origin", f"refs/heads/{branch}")
            verified = verify.split()[0] if verify else None
            if verified != head:
                result["state"] = "push_returned_success_verification_incomplete"
                return result
            result.update(state="pushed_and_verified", remote_branch=verified)
        result["unconfirmed_commits"] = []
        result["main_equals_head"] = remote_main == head
        result["main_review_pending"] = branch != "main" and remote_main != head
        return result
    except (RuntimeError, subprocess.TimeoutExpired) as error:
        # Git is invoked only with a credential-free authorized URL. Never dump environments.
        result.update(state="sync_failed_or_unconfirmed", error=str(error))
        return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt", action="store_true", help="one checked ordinary push")
    parser.add_argument("--record", action="store_true", help="append ignored local sync journal")
    args = parser.parse_args()
    result = synchronize(attempt=args.attempt)
    if args.record:
        folder = ROOT / "artifacts/operations"
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "sync-events.jsonl").open("a", encoding="utf-8") as output:
            output.write(json.dumps(result, ensure_ascii=False) + "\n")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
