"""Verify the built G0 wheel in an isolated virtual environment."""

from pathlib import Path
import os
import subprocess
import sys
import tempfile


def main():
    wheels = list(Path("dist").glob("aql-*.whl"))
    if len(wheels) != 1:
        raise SystemExit("Expected exactly one AQL wheel in dist/")

    with tempfile.TemporaryDirectory(prefix="g0-check-", dir=Path("dist").resolve()) as directory:
        root = Path(directory)
        subprocess.run([sys.executable, "-m", "venv", str(root)], check=True)
        python = root / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run(
            [str(python), "-m", "pip", "install", "--no-index", "--no-deps",
             str(wheels[0].resolve())],
            check=True,
        )
        subprocess.run(
            [str(python), "-I", "-B", "-c", """
from importlib import import_module, metadata
from pathlib import Path
import sysconfig

root = Path(sysconfig.get_path("purelib")).resolve()
names = (
    "aql", "aql.cli", "aql.common", "aql.contracts", "aql.core",
    "aql.provenance", "aql.storage", "aql.validation",
)
for name in names:
    path = Path(import_module(name).__file__).resolve()
    if not path.is_relative_to(root) or path.read_bytes():
        raise SystemExit(f"Unexpected initializer: {path}")
if metadata.metadata("aql")["Requires-Python"] != ">=3.10" or metadata.requires("aql"):
    raise SystemExit("Unexpected AQL package requirements")
print(f"Imported all {len(names)} packages from the installed wheel")
"""],
            check=True,
        )
        subprocess.run([str(python), "-m", "pip", "check"], check=True)


if __name__ == "__main__":
    main()
