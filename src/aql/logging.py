"""Single-process rotating JSON event logger with a closed structured schema.

No arbitrary messages, stack traces, or exception text are accepted. IDs are UUIDs.
This is not a general secret detector or multi-process logging coordinator.
"""

from __future__ import annotations

import json
import logging
import math
import threading
from collections.abc import Mapping
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any
from uuid import uuid4

from aql.context import current_context

EVENTS = {"runtime_state", "data_import", "validation", "task_status", "diagnostic"}
ENUMS = {
    "component": {"data", "runtime", "config", "validation", "test"},
    "state": {"created", "ready", "running", "paused", "stopped", "failed", "completed"},
    "code": {"ok", "invalid", "duplicate", "gap", "order", "rejected", "error"},
}
METRICS = {"rows", "accepted", "rejected", "duration_ms", "count"}
SENSITIVE = {"password", "token", "cookie", "authorization", "secret", "key", "credential"}


def clean_fields(fields: Mapping[str, Any]) -> tuple[dict[str, Any], int]:
    """Reject unknown fields and redact sensitive keys without retaining their names."""
    if not isinstance(fields, Mapping):
        raise ValueError("fields must be a structured mapping")
    output: dict[str, Any] = {}
    redacted = 0
    for name, value in fields.items():
        if not isinstance(name, str):
            raise ValueError("field names must be strings")
        if any(part in name.lower() for part in SENSITIVE):
            redacted += 1
            continue
        if name in ENUMS:
            if not isinstance(value, str) or value not in ENUMS[name]:
                raise ValueError("invalid enumerated log value")
            output[name] = value
        elif name == "metrics":
            if not isinstance(value, Mapping):
                raise ValueError("metrics must be a mapping")
            metrics = {}
            for metric, number in value.items():
                if not isinstance(metric, str):
                    raise ValueError("metric names must be strings")
                if any(part in metric.lower() for part in SENSITIVE):
                    redacted += 1
                    continue
                if metric not in METRICS or type(number) not in {int, float}:
                    raise ValueError("unknown metric or nonnumeric metric")
                if number < 0 or number > 1e18 or not math.isfinite(number):
                    raise ValueError("metrics must be finite and nonnegative")
                metrics[metric] = number
            output[name] = metrics
        elif name == "details":
            if not isinstance(value, Mapping) or "details" in value or "metrics" in value:
                raise ValueError("details supports one closed-schema level")
            detail, count = clean_fields(value)
            output[name] = detail
            redacted += count
        else:
            raise ValueError("unknown log field")
    return output, redacted


class StrictRotatingFileHandler(RotatingFileHandler):
    def handleError(self, record: logging.LogRecord) -> None:
        # Standard logging can swallow IO failures; propagate a fixed safe error instead.
        raise OSError("structured log write failed") from None


class JsonLogger:
    """Own exactly one handler. Caller explicitly supplies an existing absolute directory.

    Thread-safe within this instance/process. Separate instances/processes must not
    write the same file; distributed logging and inter-process rotation are unsupported.
    """

    def __init__(
        self, path: Path, *, max_bytes: int = 1_000_000, backup_count: int = 3, level: str = "INFO"
    ):
        path = Path(path)
        if not path.is_absolute() or not path.parent.is_dir():
            raise ValueError("log path must be absolute with an existing parent directory")
        if type(max_bytes) is not int or max_bytes <= 0:
            raise ValueError("max_bytes must be a positive integer")
        if type(backup_count) is not int or backup_count < 1:
            raise ValueError("backup_count must be a positive integer")
        if level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            raise ValueError("unsupported log level")
        self._lock = threading.RLock()
        self._closed = False
        self._logger = logging.getLogger("aql.events." + str(uuid4()))
        self._logger.setLevel(level)
        self._logger.propagate = False
        self._handler = StrictRotatingFileHandler(
            path, maxBytes=max_bytes, backupCount=backup_count, encoding="utf-8", delay=True
        )
        self._handler.setFormatter(logging.Formatter("%(message)s"))
        self._logger.addHandler(self._handler)

    def write(self, event: str, fields: Mapping[str, Any], *, level: str = "INFO") -> None:
        if event not in EVENTS or level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            raise ValueError("unsupported event or severity")
        cleaned, redacted = clean_fields(fields)
        payload = {
            "schema_version": "1.0",
            "level": level,
            "timestamp": datetime.now(UTC).isoformat(),
            **current_context(),
            "event": event,
            "fields": cleaned,
            "redacted_fields": redacted,
        }
        serialized = json.dumps(payload, ensure_ascii=False, allow_nan=False)
        with self._lock:
            if self._closed:
                raise ValueError("logger is closed")
            self._logger.log(getattr(logging, level), serialized)
            self._handler.flush()

    def flush(self) -> None:
        with self._lock:
            if not self._closed:
                self._handler.flush()

    def close(self) -> None:
        with self._lock:
            if not self._closed:
                self._handler.flush()
                self._handler.close()
                self._logger.removeHandler(self._handler)
                self._closed = True

    def __enter__(self) -> JsonLogger:
        return self

    def __exit__(self, *_: object) -> None:
        self.close()
