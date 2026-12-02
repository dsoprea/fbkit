"""Periodic framebuffer redraw while polling for input (fbcon keepalive)."""

import time
from collections.abc import Callable
from typing import TypeVar

import framebuffer.fb

DEFAULT_KEEPALIVE_SECONDS = 5.0

_T = TypeVar("_T")


def wait_with_keepalive(
        framebuffer: framebuffer.fb.Framebuffer,
        redraw: Callable[[], None],
        poll_key: Callable[[float], _T | None],
        timeout: float,
        *,
        keepalive_seconds: float = DEFAULT_KEEPALIVE_SECONDS) -> _T | None:
    """Redraw periodically until poll_key returns a value or timeout elapses.

    Calls sync_geometry and redraw before each poll. Use timeout <= 0 for a
    single poll_key invocation with no keepalive redraw loop.
    """

    if timeout <= 0:
        return poll_key(timeout)

    start = time.monotonic()
    infinite = timeout == float("inf")

    while True:
        if infinite:
            remaining = keepalive_seconds
        else:
            remaining = timeout - (time.monotonic() - start)
            if remaining <= 0:
                return None

        poll_timeout = min(remaining, keepalive_seconds)
        framebuffer.sync_geometry()
        redraw()
        key = poll_key(poll_timeout)
        if key is not None:
            return key