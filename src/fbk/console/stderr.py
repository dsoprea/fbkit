"""Detect when stdout/stderr is an interactive console TTY (fbcon safety)."""

import os
import sys
from typing import TextIO


def stream_is_interactive_tty(stream: TextIO) -> bool:
    """Return True when stream is a TTY (writing may repaint over mmap'd fb0)."""

    try:
        file_descriptor = stream.fileno()
    except (ValueError, OSError, AttributeError):
        return False

    try:
        return os.isatty(file_descriptor)
    except OSError:
        return False


def stderr_is_interactive_tty(stream: TextIO | None = None) -> bool:
    """Return True when stderr is a TTY (writing may repaint over mmap'd fb0)."""

    if stream is None:
        stream = sys.stderr

    return stream_is_interactive_tty(stream)


def write_line_safe(message: str, *, stream: TextIO | None = None) -> None:
    """Write a line when stream is not an interactive console TTY on fbcon."""

    if stream is None:
        stream = sys.stderr

    if stream_is_interactive_tty(stream):
        return

    stream.write(message)
    if not message.endswith("\n"):
        stream.write("\n")
    stream.flush()