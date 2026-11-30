"""Offline CSV validate/import/query CLI. No exchange APIs or order execution."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import sqlite3
import sys
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path

from aql.contracts import utc_time
from aql.data import BarStore, encode, read_csv


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    for name in ("validate", "import", "query"):
        command = commands.add_parser(name)
        command.add_argument("--as-of", required=True, help="Explicit UTC availability boundary")
        command.add_argument(
            "--knowledge",
            choices=("observed", "source"),
            default="observed",
            help="observed requires ingestion time; source assumes published availability",
        )
        command.add_argument("--cutoff", help="UTC bar-close boundary; defaults to --as-of")
        if name != "query":
            command.add_argument("--csv", required=True, type=Path)
        if name != "validate":
            command.add_argument("--db", required=True, type=Path)
    return root


def boundary(value: str) -> datetime:
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    utc_time(instant)
    return instant


def main(argv: list[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        instant = boundary(arguments.as_of)
        cutoff = boundary(arguments.cutoff) if arguments.cutoff else instant
        if arguments.command == "query":
            store = BarStore(arguments.db, readonly=True)
            try:
                bars = store.as_of(
                    instant, cutoff, require_ingested=arguments.knowledge == "observed"
                )
            finally:
                store.close()
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "as_of": instant.isoformat(),
                        "knowledge": arguments.knowledge,
                        "source_replay_assumption": arguments.knowledge == "source",
                        "bars": [json.loads(encode(bar)) for bar in bars],
                    },
                    sort_keys=True,
                )
            )
            return 0
        data = arguments.csv.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        report = read_csv(io.StringIO(data.decode("utf-8-sig")))
        output = {
            "dataset_sha256": digest,
            "knowledge": arguments.knowledge,
            "source_replay_assumption": arguments.knowledge == "source",
            "rows": report.total_rows,
            "accepted": len(report.bars),
            "issues": [asdict(item) for item in report.issues],
        }
        if report.issues:
            print(json.dumps({**output, "status": "invalid"}, sort_keys=True))
            return 2
        if arguments.knowledge == "observed" and any(
            bar.ingested_at is None for bar in report.bars
        ):
            print(json.dumps({**output, "status": "invalid", "code": "unknown_ingestion"}))
            return 2
        eligible = [
            bar
            for bar in report.bars
            if bar.available_at <= instant
            and bar.event_time + timedelta(seconds=bar.timeframe_seconds) <= cutoff
            and (bar.ingested_at is None or bar.ingested_at <= instant)
        ]
        output.update({"eligible": len(eligible), "filtered_out": len(report.bars) - len(eligible)})
        if arguments.command == "import":
            store = BarStore(arguments.db)
            try:
                output["inserted"] = store.put(eligible)
            finally:
                store.close()
        print(json.dumps({**output, "status": "ok"}, sort_keys=True))
        return 0
    except (ValueError, OSError, sqlite3.Error, TypeError):
        # Do not echo paths, raw data, credentials or exception strings supplied by the input.
        print(json.dumps({"status": "error", "code": "invalid_input_or_store"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
