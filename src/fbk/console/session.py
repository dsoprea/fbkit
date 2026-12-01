"""Linux VT cursor and screen-blanking helpers for framebuffer kiosk sessions."""

import contextlib
import os
import sys

_CURSOR_HIDE = b"\x1b[?25l"
_CURSOR_SHOW = b"\x1b[?25h"
# Linux console blank interval in minutes (setterm -blank); 0 disables blanking.
CONSOLE_BLANK_DEFAULT_MINUTES = 10


def choose_cursor_tty_fd() -> int | None:
    """Return the fd of the first TTY among stdout and stderr, or None."""

    for stream in (sys.stdout, sys.stderr):
        try:
            file_descriptor = stream.fileno()
        except (ValueError, OSError):
            continue
        if os.isatty(file_descriptor):
            return file_descriptor

    return None


def set_tty_cursor_visible(file_descriptor: int, visible: bool) -> None:
    sequence = _CURSOR_SHOW if visible else _CURSOR_HIDE
    try:
        os.write(file_descriptor, sequence)
    except OSError:
        pass


def set_tty_console_blanking(file_descriptor: int, prevent: bool) -> None:
    """Toggle Linux VT screen blanking (ESC [ 9 ; n ] ) on a console TTY."""

    blank_minutes = 0 if prevent else CONSOLE_BLANK_DEFAULT_MINUTES
    try:
        os.write(
            file_descriptor,
            "\x1b[9;{0}]".format(blank_minutes).encode("ascii"))
    except OSError:
        pass


@contextlib.contextmanager
def console_show_session(file_descriptor: int | None):
    """Disable blanking and hide the text cursor for a full-screen fb session."""

    if file_descriptor is None:
        yield
        return

    set_tty_console_blanking(file_descriptor, prevent=True)
    set_tty_cursor_visible(file_descriptor, visible=False)
    try:
        yield
    finally:
        set_tty_cursor_visible(file_descriptor, visible=True)
        set_tty_console_blanking(file_descriptor, prevent=False)