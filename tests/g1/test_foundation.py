import csv
import io
import json
import tempfile
import unittest
from dataclasses import asdict, replace
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from pathlib import Path

from aql.contracts import Bar, ContractError
from aql.data import BarStore, read_csv
from aql.platform import ConfigurationError, Runtime, Settings, State, event_json


def sample() -> Bar:
    return Bar(
        "BTCUSDT",
        "fixture",
        60,
        datetime(2026, 1, 1, tzinfo=UTC),
        datetime(2026, 1, 1, 0, 2, tzinfo=UTC),
        Decimal("10"),
        Decimal("12"),
        Decimal("9"),
        Decimal("11"),
        Decimal("1"),
        "fixture",
        "base",
    )


def csv_text(bars: list[Bar]) -> str:
    output = io.StringIO()
    writer = csv.DictWriter(output, list(asdict(sample())))
    writer.writeheader()
    for bar in bars:
        writer.writerow(asdict(bar))
    return output.getvalue()


class ContractTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(sample().schema_version, "1.0")

    def test_invalid_values(self):
        invalid = [
            {"closed": False},
            {"open": Decimal("NaN")},
            {"volume": Decimal("Infinity")},
            {"close": Decimal("-1")},
            {"low": Decimal("11")},
            {"open": 10.0},
            {"timeframe_seconds": True},
            {"event_time": datetime(2026, 1, 1)},
            {"available_at": sample().event_time},
            {"source": " "},
            {"schema_version": "2.0"},
            {"volume_unit": "unknown"},
            {"ingested_at": datetime(2026, 1, 1)},
        ]
        for changes in invalid:
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                replace(sample(), **changes)

    def test_non_utc_rejected(self):
        from datetime import timezone

        with self.assertRaises(ContractError):
            local_time = sample().event_time.astimezone(timezone(timedelta(hours=8)))
            replace(sample(), event_time=local_time)


class CSVTests(unittest.TestCase):
    def test_roundtrip_duplicate_and_gap(self):
        bar = sample()
        gap = replace(
            bar,
            event_time=bar.event_time + timedelta(minutes=3),
            available_at=bar.available_at + timedelta(minutes=3),
        )
        result = read_csv(io.StringIO(csv_text([bar, bar, gap, bar])))
        self.assertEqual(result.total_rows, 4)
        self.assertEqual(len(result.bars), 2)
        self.assertEqual([x.code for x in result.issues], ["duplicate", "gap", "duplicate"])

    def test_invalid_row_and_missing_header(self):
        text = csv_text([sample()]).replace(",10,12,9,11,1,", ",NaN,12,9,11,1,")
        self.assertEqual(len(read_csv(io.StringIO(text)).issues), 1)
        with self.assertRaises(ContractError):
            read_csv(io.StringIO("symbol,open\nBTC,1"))

    def test_order_rejected(self):
        bar = sample()
        earlier = replace(bar, event_time=bar.event_time - timedelta(minutes=1))
        result = read_csv(io.StringIO(csv_text([bar, earlier])))
        self.assertEqual([x.code for x in result.issues], ["order"])


class StoreTests(unittest.TestCase):
    def test_asof_idempotency_conflict_rollback_and_existing_table(self):
        import sqlite3

        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bars.sqlite3"
            connection = sqlite3.connect(path)
            connection.execute("CREATE TABLE keep_me (value TEXT)")
            connection.execute("INSERT INTO keep_me VALUES ('retained')")
            connection.commit()
            connection.close()
            original = path.read_bytes()
            with self.assertRaises(ContractError):
                BarStore(path)
            self.assertEqual(path.read_bytes(), original)
            store = BarStore(Path(directory) / "aql.sqlite3")
            try:
                bar = sample()
                self.assertEqual(store.put([bar]), 1)
                self.assertEqual(store.put([bar]), 0)
                self.assertEqual(store.as_of(bar.available_at - timedelta(seconds=1)), [])
                self.assertEqual(store.as_of(bar.available_at), [bar])
                self.assertEqual(store.as_of(bar.available_at, cutoff=bar.event_time), [])
                new = replace(bar, event_time=bar.event_time + timedelta(minutes=1))
                with self.assertRaises(ContractError):
                    store.put([new, replace(bar, volume=Decimal("2"))])
                self.assertEqual(store.as_of(bar.available_at), [bar])
                self.assertEqual(
                    store.connection.execute("PRAGMA application_id").fetchone()[0], 0x41514C31
                )
            finally:
                store.close()


class PlatformTests(unittest.TestCase):
    def test_paper_only_and_precedence(self):
        self.assertEqual(
            Settings.load({"log_level": "DEBUG"}, {"AQL_LOG_LEVEL": "ERROR"}).log_level, "ERROR"
        )
        for values, env in [
            ({"mode": "live"}, {}),
            ({}, {"AQL_MODE": "live"}),
            ({"bogus": "1"}, {}),
        ]:
            with self.assertRaises(ConfigurationError):
                Settings.load(values, env)

    def test_recursive_redaction(self):
        output = event_json(
            "fixture",
            {
                "api_key": "secret-value",
                "items": [{"Authorization": "hidden-value", "symbol": "BTC"}],
            },
        )
        self.assertNotIn("secret-value", output)
        self.assertNotIn("hidden-value", output)
        self.assertEqual(json.loads(output)["fields"]["items"][0]["symbol"], "BTC")

    def test_runtime_transitions(self):
        runtime = Runtime(Settings())
        with self.assertRaises(ValueError):
            runtime.transition(State.RUNNING, "start")
        for target in [State.READY, State.RUNNING, State.PAUSED, State.RUNNING, State.STOPPED]:
            runtime.transition(target, "test")
        self.assertEqual(len(runtime.history), 5)
        with self.assertRaises(ValueError):
            runtime.transition(State.RUNNING, "restart")


if __name__ == "__main__":
    unittest.main()
