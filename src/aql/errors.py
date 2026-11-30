"""Stable public failure categories; raw exception data never becomes user output."""

from __future__ import annotations

import sqlite3
from enum import StrEnum


class ErrorCode(StrEnum):
    CONFIGURATION = "configuration_invalid"
    DATA = "data_invalid"
    STORAGE = "storage_failed"
    SOURCE = "public_source_failed"
    INTERNAL = "internal_failure"


MESSAGES = {
    ErrorCode.CONFIGURATION: "Configuration is invalid or unsupported.",
    ErrorCode.DATA: "Input violates the data contract.",
    ErrorCode.STORAGE: "Storage operation failed or was rejected.",
    ErrorCode.SOURCE: "Public data retrieval failed or was rejected.",
    ErrorCode.INTERNAL: "Operation failed safely.",
}


class AqlError(Exception):
    code = ErrorCode.INTERNAL


class ConfigurationError(AqlError, ValueError):
    code = ErrorCode.CONFIGURATION


class PublicSourceError(AqlError, ValueError):
    code = ErrorCode.SOURCE


def public_error(error: Exception) -> dict[str, str]:
    if isinstance(error, AqlError):
        code = error.code
    elif isinstance(error, sqlite3.Error):
        code = ErrorCode.STORAGE
    elif isinstance(error, (ValueError, TypeError, UnicodeError)):
        code = ErrorCode.DATA
    elif isinstance(error, OSError):
        code = ErrorCode.STORAGE
    else:
        code = ErrorCode.INTERNAL
    return {"code": code.value, "message": MESSAGES[code]}
