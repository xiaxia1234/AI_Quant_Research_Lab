"""Paper-only offline configuration, redacted event logs and controlled runtime states."""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class ConfigurationError(ValueError):
    """Configuration is invalid or attempts to enable unsupported live execution."""


@dataclass(frozen=True)
class Settings:
    mode: str = "paper"
    log_level: str = "INFO"

    def __post_init__(self) -> None:
        if self.mode != "paper":
            raise ConfigurationError("only offline paper mode is supported")
        if self.log_level not in {"DEBUG", "INFO", "WARNING", "ERROR"}:
            raise ConfigurationError("invalid log level")

    @classmethod
    def load(cls, values: dict[str, str], environment: dict[str, str]) -> Settings:
        """Defaults < supplied mapping < explicit AQL_MODE/AQL_LOG_LEVEL environment mapping."""
        unknown = set(values) - {"mode", "log_level"}
        if unknown:
            raise ConfigurationError("unknown configuration keys: " + ", ".join(sorted(unknown)))
        options = dict(values)
        for env_key, key in (("AQL_MODE", "mode"), ("AQL_LOG_LEVEL", "log_level")):
            if env_key in environment:
                options[key] = environment[env_key]
        return cls(**options)


SENSITIVE = {"password", "token", "cookie", "authorization", "secret", "key", "credential"}


def redact(value: Any) -> Any:
    """Redact structured fields by key, recursively. Never log free-form credential values."""
    if isinstance(value, dict):
        return {
            str(key): "[REDACTED]"
            if any(part in str(key).lower() for part in SENSITIVE)
            else redact(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [redact(item) for item in value]
    return value


def event_json(event: str, fields: dict[str, Any]) -> str:
    return json.dumps({"event": event, "fields": redact(fields)}, ensure_ascii=False)


class State(StrEnum):
    CREATED = "created"
    READY = "ready"
    RUNNING = "running"
    PAUSED = "paused"
    STOPPED = "stopped"
    FAILED = "failed"


class Runtime:
    ALLOWED = {
        State.CREATED: {State.READY, State.FAILED},
        State.READY: {State.RUNNING, State.STOPPED, State.FAILED},
        State.RUNNING: {State.PAUSED, State.STOPPED, State.FAILED},
        State.PAUSED: {State.RUNNING, State.STOPPED, State.FAILED},
        State.STOPPED: set(),
        State.FAILED: set(),
    }

    def __init__(self, settings: Settings):
        self.settings = settings
        self.state = State.CREATED
        self.history: list[tuple[State, State, str]] = []

    def transition(self, target: State, reason: str) -> None:
        if not isinstance(target, State) or target not in self.ALLOWED[self.state]:
            raise ValueError("illegal runtime state transition")
        if not reason.strip():
            raise ValueError("transition reason is required")
        self.history.append((self.state, target, reason))
        self.state = target
