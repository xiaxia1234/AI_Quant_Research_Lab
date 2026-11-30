"""Bounded strict JSON configuration. Defaults < file < explicitly supplied environment."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path

from aql.errors import ConfigurationError
from aql.platform import Settings

MAX_CONFIG_BYTES = 65_536
ALLOWED = {"mode", "log_level"}
ENVIRONMENT_KEYS = {"AQL_MODE": "mode", "AQL_LOG_LEVEL": "log_level"}


def unique_pairs(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ConfigurationError("duplicate configuration key")
        result[key] = value
    return result


def load_settings(
    path: str | Path | None = None, environment: Mapping[str, str] | None = None
) -> Settings:
    values = {}
    if path is not None:
        try:
            with Path(path).open("rb") as stream:
                raw = stream.read(MAX_CONFIG_BYTES + 1)
            if len(raw) > MAX_CONFIG_BYTES:
                raise ConfigurationError("configuration exceeds size limit")
            values = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique_pairs)
        except (OSError, UnicodeError, json.JSONDecodeError) as error:
            raise ConfigurationError("configuration cannot be read") from error
    if not isinstance(values, dict) or set(values) - ALLOWED:
        raise ConfigurationError("configuration must contain only supported keys")
    env = {} if environment is None else environment
    for name, key in ENVIRONMENT_KEYS.items():
        if name in env:
            values[key] = env[name]
    if any(not isinstance(value, str) for value in values.values()):
        raise ConfigurationError("configuration values must be strings")
    try:
        return Settings(**values)
    except (ValueError, TypeError) as error:
        raise ConfigurationError("configuration violates paper-only policy") from error
