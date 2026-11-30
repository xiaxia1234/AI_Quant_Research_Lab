"""Install the built wheel into a disposable offline venv and run its CLI fixture."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    wheels = list((ROOT / "dist").glob("aql_research_lab-*.whl"))
    if len(wheels) != 1:
        raise ValueError("expected exactly one current wheel")
    wheel = wheels[0]
    with ZipFile(wheel) as archive:
        files = archive.namelist()
        if not {"aql/__main__.py", "aql/contracts.py", "aql/revisions.py"}.issubset(files):
            raise ValueError("wheel missing runnable modules")
        if any(name.startswith(("docs/", ".env", ".git/")) for name in files):
            raise ValueError("wheel contains non-runtime archive/configuration material")
    with tempfile.TemporaryDirectory(prefix="aql-wheel-") as folder:
        env = Path(folder) / "env"
        subprocess.run([sys.executable, "-m", "venv", str(env)], check=True)
        python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        environment = dict(os.environ)
        environment.pop("PYTHONPATH", None)
        subprocess.run(
            [str(python), "-m", "pip", "install", "--no-index", "--no-deps", str(wheel)],
            cwd=folder, env=environment, check=True, capture_output=True,
        )
        fixture = ROOT / "tests/g1/fixtures/synthetic_bars.csv"
        command = [
            str(python), "-B", "-m", "aql", "validate", "--csv", str(fixture),
            "--as-of", "2026-01-01T00:03:00Z",
        ]
        result = subprocess.run(
            command, cwd=folder, env=environment, check=True, capture_output=True, text=True,
        )
        payload = json.loads(result.stdout)
        if payload["status"] != "ok" or payload["eligible"] != 2:
            raise ValueError("installed wheel failed offline fixture")
    print(json.dumps({
        "wheel": wheel.name, "sha256": hashlib.sha256(wheel.read_bytes()).hexdigest(),
        "installed_offline": True, "fixture_kind": "synthetic", "eligible": 2,
    }))


if __name__ == "__main__":
    main()
