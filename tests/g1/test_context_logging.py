import asyncio
import json
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from aql.context import bind_context, current_context, scope
from aql.logging import JsonLogger


class ContextTests(unittest.TestCase):
    def test_nested_and_exception_restore(self):
        self.assertIsNone(current_context()["run_id"])
        outer_id = str(uuid4())
        with scope(outer_id):
            self.assertEqual(current_context()["run_id"], outer_id)
            with self.assertRaises(RuntimeError), scope():
                self.assertNotEqual(current_context()["run_id"], outer_id)
                raise RuntimeError("fixture")
            self.assertEqual(current_context()["run_id"], outer_id)
        self.assertIsNone(current_context()["run_id"])
        with self.assertRaises(ValueError), scope("arbitrary-message"):
            pass
        self.assertIsNone(current_context()["run_id"])

    def test_thread_explicit_binding(self):
        with ThreadPoolExecutor(max_workers=2) as executor:
            with scope() as expected:
                bound = bind_context(current_context)
                self.assertIsNone(executor.submit(current_context).result()["run_id"])
            self.assertEqual(executor.submit(bound).result(), expected)
            self.assertEqual(executor.submit(bound).result(), expected)
        self.assertIsNone(current_context()["run_id"])

    def test_async_tasks_are_isolated(self):
        async def scenario():
            parent = str(uuid4())

            async def worker(identity):
                self.assertEqual(current_context()["run_id"], parent)
                with scope(identity):
                    await asyncio.sleep(0)
                    self.assertEqual(current_context()["run_id"], identity)
                self.assertEqual(current_context()["run_id"], parent)

            with scope(parent):
                await asyncio.gather(worker(str(uuid4())), worker(str(uuid4())))
                self.assertEqual(current_context()["run_id"], parent)

        asyncio.run(scenario())
        self.assertIsNone(current_context()["run_id"])


class LoggerTests(unittest.TestCase):
    def test_json_context_redaction_and_exception_close(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            with scope() as expected:
                with self.assertRaises(RuntimeError):
                    with JsonLogger(path) as logger:
                        logger.write(
                            "validation",
                            {
                                "component": "test",
                                "api_secret": "never-log",
                                "details": {"state": "ready", "TOKEN": "never-log"},
                            },
                        )
                        raise RuntimeError("do-not-log-exception")
            data = path.read_text()
            self.assertNotIn("never-log", data)
            self.assertNotIn("do-not-log-exception", data)
            value = json.loads(data)
            self.assertEqual(value["run_id"], expected["run_id"])
            self.assertEqual(value["schema_version"], "1.0")
            self.assertEqual(value["level"], "INFO")
            self.assertEqual(value["redacted_fields"], 2)
            self.assertEqual(
                datetime.fromisoformat(value["timestamp"]).utcoffset().total_seconds(), 0
            )
            with self.assertRaises(ValueError):
                logger.write("diagnostic", {})
            logger.close()

    def test_rotation_bounded(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            with JsonLogger(path, max_bytes=400, backup_count=2) as logger:
                for i in range(20):
                    logger.write("data_import", {"metrics": {"count": i}})
                logger.flush()
            files = list(Path(directory).glob("events.jsonl*"))
            self.assertEqual(len(files), 3)
            for file in files:
                for line in file.read_text().splitlines():
                    self.assertEqual(json.loads(line)["event"], "data_import")

    def test_closed_schema_and_configuration(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            for options in (
                {"max_bytes": 0},
                {"max_bytes": True},
                {"backup_count": 0},
                {"level": "TRACE"},
            ):
                with self.subTest(options=options), self.assertRaises(ValueError):
                    JsonLogger(path, **options)
            with self.assertRaises(ValueError):
                JsonLogger(Path("relative.jsonl"))
            with JsonLogger(path) as logger:
                for fields in (
                    {"message": "secret"},
                    {"component": "free-form-secret"},
                    {"metrics": {"count": float("inf")}},
                    {"metrics": {"count": True}},
                    {"metrics": {"count": -1}},
                    {"details": {"message": "secret"}},
                ):
                    with self.subTest(fields=fields), self.assertRaises(ValueError):
                        logger.write("diagnostic", fields)
            self.assertFalse(path.exists())

    def test_write_failure_is_observable(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "is_directory"
            path.mkdir()
            with (
                JsonLogger(path) as logger,
                self.assertRaisesRegex(OSError, "structured log write failed"),
            ):
                logger.write("diagnostic", {"code": "ok"})

    def test_single_instance_threaded_writes_are_complete(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.jsonl"
            with JsonLogger(path, max_bytes=1_000_000) as logger:
                with ThreadPoolExecutor(max_workers=4) as executor:
                    list(
                        executor.map(
                            lambda count: logger.write(
                                "diagnostic", {"metrics": {"count": count}}, level="WARNING"
                            ),
                            range(40),
                        )
                    )
            rows = [json.loads(line) for line in path.read_text().splitlines()]
            self.assertEqual(len(rows), 40)
            self.assertEqual({row["fields"]["metrics"]["count"] for row in rows}, set(range(40)))
            self.assertTrue(all(row["level"] == "WARNING" for row in rows))
            self.assertTrue(all(row["schema_version"] == "1.0" for row in rows))
