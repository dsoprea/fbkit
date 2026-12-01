"""Detect when stderr is an interactive console TTY (fbcon safety)."""

import os
import sys


def stderr_is_interactive_tty(stream=None) -> bool:
    """Return True when stderr is a TTY (writing may repaint over mmap'd fb0)."""

    if stream is None:
        stream = sys.stderr

    try:
        file_descriptor = stream.fileno()
    except (ValueError, OSError, AttributeError):
        return False

    try:
        return os.isatty(file_descriptor)
    except OSError:
        return False