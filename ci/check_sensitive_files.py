"""Heuristic guard for common secret-bearing filenames and obvious credential strings."""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_NAMES = {".env", "id_rsa", "id_ed25519", "credentials.json", "secrets.json"}
PATTERNS = [
    re.compile(
        r"(?i)(?:api[_-]?key|api[_-]?secret|secret[_-]?key)"
        r"\s*[:=]\s*['\"]?[A-Za-z0-9_./+=-]{20,}"
    ),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
]


def tracked_paths() -> list[Path]:
    try:
        output = subprocess.check_output(
            ["git", "ls-files", "-co", "--exclude-standard"],
            cwd=ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return [ROOT / item for item in output.splitlines() if (ROOT / item).is_file()]
    except (OSError, subprocess.CalledProcessError):
        return [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts]


def main() -> int:
    failures = []
    for path in tracked_paths():
        if path.name.lower() in FORBIDDEN_NAMES:
            failures.append(f"forbidden secret filename: {path.relative_to(ROOT)}")
            continue
        try:
            contents = path.read_text(encoding="utf-8")
        except (UnicodeError, OSError):
            continue
        if any(pattern.search(contents) for pattern in PATTERNS):
            failures.append(f"possible credential material: {path.relative_to(ROOT)}")

    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("Sensitive-file heuristic scan passed (not a substitute for dedicated secret scanning).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
