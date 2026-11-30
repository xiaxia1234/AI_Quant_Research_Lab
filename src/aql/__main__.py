"""Paper-only research CLI: offline data and optional unauthenticated public market data."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import sqlite3
import sys
from dataclasses import asdict
from datetime import datetime, timedelta
from pathlib import Path

from aql.configuration import load_settings
from aql.contracts import utc_time
from aql.data import BarStore, encode, read_csv
from aql.errors import public_error
from aql.pipeline import PipelineError, import_revisions, query_revisions


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    root.add_argument("--config", type=Path, help="Explicit paper-only JSON configuration")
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
    for name in ("revision-import", "revision-query", "revision-history"):
        command = commands.add_parser(name)
        command.add_argument("--as-of", required=True)
        command.add_argument("--cutoff")
        command.add_argument("--knowledge", choices=("observed", "source"), default="observed")
        command.add_argument("--db", required=True, type=Path)
        if name == "revision-import":
            command.add_argument("--jsonl", required=True, type=Path)
    public = commands.add_parser("public-fetch", help="Unauthenticated public USD-M klines")
    public.add_argument("--symbol", required=True)
    public.add_argument("--interval", required=True)
    public.add_argument("--start-ms", type=int)
    public.add_argument("--end-ms", type=int)
    public.add_argument("--limit", type=int, default=10)
    public.add_argument("--timeout", type=float, default=10)
    public.add_argument(
        "--output-csv", type=Path, help="Create a new CSV exclusively; never overwrite"
    )
    return root


def boundary(value: str) -> datetime:
    instant = datetime.fromisoformat(value.replace("Z", "+00:00"))
    utc_time(instant)
    return instant


def main(argv: list[str] | None = None) -> int:
    arguments = parser().parse_args(argv)
    try:
        load_settings(arguments.config, os.environ)
        if arguments.command == "public-fetch":
            # Import/request only after paper-only configuration has been validated.
            from aql import public_data

            output = arguments.output_csv
            if output is not None and os.path.lexists(output):
                raise FileExistsError("output already exists")
            batch = public_data.fetch_klines(
                arguments.symbol,
                arguments.interval,
                start_ms=arguments.start_ms,
                end_ms=arguments.end_ms,
                limit=arguments.limit,
                timeout=arguments.timeout,
            )
            csv_sha256 = None
            if output is not None:
                contents = public_data.encode_public_csv(batch)
                # Exclusive creation also prevents overwrite if another writer wins the race.
                with output.open("x", encoding="utf-8", newline="") as stream:
                    stream.write(contents)
                csv_sha256 = hashlib.sha256(contents.encode("utf-8")).hexdigest()
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "schema_version": "1.0",
                        "count": len(batch.bars),
                        "request_url": batch.request_url,
                        "raw_sha256": batch.raw_sha256,
                        "received_at": batch.received_at.isoformat(),
                        "availability_basis": batch.availability_basis,
                        "request_started_at": (
                            batch.request_started_at.isoformat()
                            if batch.request_started_at
                            else None
                        ),
                        "snapshot_cutoff": (
                            batch.snapshot_cutoff.isoformat() if batch.snapshot_cutoff else None
                        ),
                        "closure_basis": batch.closure_basis,
                        "issues": list(batch.issues),
                        "output_csv_created": output is not None,
                        "csv_sha256": csv_sha256,
                        "bars": [json.loads(encode(bar)) for bar in batch.bars],
                    },
                    sort_keys=True,
                )
            )
            return 0
        instant = boundary(arguments.as_of)
        cutoff = boundary(arguments.cutoff) if arguments.cutoff else instant
        if arguments.command.startswith("revision-"):
            options = {"as_of": instant, "knowledge": arguments.knowledge, "cutoff": cutoff}
            if arguments.command == "revision-import":
                summary = import_revisions(arguments.jsonl, arguments.db, **options)
            else:
                summary = query_revisions(
                    arguments.db, history=arguments.command == "revision-history", **options
                )
            print(json.dumps(summary, sort_keys=True))
            return 0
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
    except PipelineError as error:
        print(
            json.dumps({"status": "error", **public_error(error), "detail_code": error.code}),
            file=sys.stderr,
        )
        return 2
    except (ValueError, OSError, sqlite3.Error, TypeError) as error:
        # Public error messages are fixed; never echo raw input or exception strings.
        print(json.dumps({"status": "error", **public_error(error)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
