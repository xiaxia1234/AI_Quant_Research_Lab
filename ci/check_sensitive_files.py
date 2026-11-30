"""Heuristic secret guard; print paths only, never matched values."""
from __future__ import annotations

import os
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


def tracked_paths(root: Path = ROOT) -> list[Path]:
    """Read NUL-separated names: Git's quoted Unicode output is not a filename."""
    output = subprocess.check_output(
        ["git", "ls-files", "-z", "-co", "--exclude-standard"],
        cwd=root,
        stderr=subprocess.DEVNULL,
    )
    return sorted({root / os.fsdecode(item) for item in output.split(b"\0") if item})


def scan(root: Path = ROOT) -> list[str]:
    failures = []
    for path in tracked_paths(root):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if path.name.lower() in FORBIDDEN_NAMES:
            failures.append(f"forbidden secret filename: {relative}")
            continue
        try:
            contents = path.read_text(encoding="utf-8")
        except UnicodeError:
            continue  # Binary files are not credential-text scanned.
        if any(pattern.search(contents) for pattern in PATTERNS):
            failures.append(f"possible credential material: {relative}")
    return failures


def main() -> int:
    try:
        failures = scan()
    except (OSError, subprocess.CalledProcessError):
        print(
            "Sensitive-file scan could not enumerate/read files; failing closed.", file=sys.stderr
        )
        return 2
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print("Sensitive-file heuristic scan passed; binary/ignored files are outside its scope.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
