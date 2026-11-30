"""Scoped UUID identifiers for synchronous, asyncio and explicitly bound thread work.

Context is process-local; this module does not propagate across process boundaries.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar, copy_context
from typing import ParamSpec, TypeVar
from uuid import UUID, uuid4

_RUN: ContextVar[str | None] = ContextVar("aql_run_id", default=None)
_CORRELATION: ContextVar[str | None] = ContextVar("aql_correlation_id", default=None)
P = ParamSpec("P")
T = TypeVar("T")


def identifier(value: str | UUID | None) -> str:
    """Only canonical UUID identifiers are accepted, never arbitrary message strings."""
    return str(uuid4() if value is None else UUID(str(value)))


def current_context() -> dict[str, str | None]:
    return {"run_id": _RUN.get(), "correlation_id": _CORRELATION.get()}


@contextmanager
def scope(
    run_id: str | UUID | None = None, correlation_id: str | UUID | None = None
) -> Iterator[dict[str, str | None]]:
    run = identifier(run_id)
    correlation = identifier(correlation_id)
    run_token = _RUN.set(run)
    correlation_token = _CORRELATION.set(correlation)
    try:
        yield current_context()
    finally:
        _CORRELATION.reset(correlation_token)
        _RUN.reset(run_token)


def bind_context(function: Callable[P, T]) -> Callable[P, T]:
    """Capture now for explicit thread dispatch; each call gets an independent copy.

    Use for synchronous functions submitted to a thread executor. Async tasks inherit
    their context at task creation; wrapping an async function here is not propagation.
    """
    captured = copy_context()

    def invoke(*args: P.args, **kwargs: P.kwargs) -> T:
        return captured.copy().run(function, *args, **kwargs)

    return invoke
