"""Raw TTY key reads for framebuffer operator controls."""

import contextlib
import io
import os
import select
import sys
import termios
import tty

KEY_UP = b"\x1b[A"
KEY_DOWN = b"\x1b[B"
KEY_LEFT = b"\x1b[D"
KEY_RIGHT = b"\x1b[C"

NAVIGATION_KEY_UNRECOGNIZED = "unrecognized"


def _read_tty_byte_sequence_after_first_byte(
        standard_input_fd: int,
        first_byte: bytes,
        followup_timeout_seconds: float) -> bytes:
    """Read an arrow-key suffix after Escape when more bytes arrive."""

    byte_sequence = first_byte
    if byte_sequence != b"\x1b":
        return byte_sequence

    ready_fds, _, _ = select.select(
        [standard_input_fd], [], [], followup_timeout_seconds)
    if ready_fds:
        byte_sequence += os.read(standard_input_fd, 1)
        ready_fds, _, _ = select.select(
            [standard_input_fd], [], [], followup_timeout_seconds)
        if ready_fds:
            byte_sequence += os.read(standard_input_fd, 1)

    return byte_sequence


def _logical_key_name_from_tty_byte_sequence(byte_sequence: bytes) -> str | None:
    """Map a raw byte sequence from the terminal to a logical key name."""

    if byte_sequence == KEY_UP:
        return "up"
    if byte_sequence == KEY_DOWN:
        return "down"
    if byte_sequence == KEY_LEFT:
        return "left"
    if byte_sequence == KEY_RIGHT:
        return "right"
    if byte_sequence == b" ":
        return "space"
    if byte_sequence in (b"\r", b"\n"):
        return "enter"
    if byte_sequence == b"\x1b":
        return "quit"
    if byte_sequence in (b"s", b"S"):
        return "screenshot"

    return None


def read_tty_key_from_ready_fd(
        standard_input_fd: int,
        followup_timeout_seconds: float = 0.05) -> str | None:
    """Decode one key when select already reported stdin readable.

    The caller should hold cbreak or raw mode on the fd (SSH needs cbreak
    for Escape to arrive without line buffering).
    """

    ready_fds, _, _ = select.select([standard_input_fd], [], [], 0.0)
    if not ready_fds:
        return None

    first_byte = os.read(standard_input_fd, 1)
    if not first_byte:
        return None

    byte_sequence = _read_tty_byte_sequence_after_first_byte(
        standard_input_fd,
        first_byte,
        followup_timeout_seconds)

    return _logical_key_name_from_tty_byte_sequence(byte_sequence)


def _map_tty_key_result(logical_key_name: str | None) -> str | None:
    if logical_key_name is None:
        return NAVIGATION_KEY_UNRECOGNIZED

    return logical_key_name


class NavigationKeyboardSession:
    """Hold stdin in cbreak so Escape is visible between short polls."""

    def __init__(self) -> None:
        self._standard_input_fd: int | None = None
        self._saved_terminal_attributes = None

    def _terminal_ready(self) -> bool:
        if self._standard_input_fd is None:
            return False

        return os.isatty(self._standard_input_fd)

    def __enter__(self) -> "NavigationKeyboardSession":
        try:
            standard_input_fd = sys.stdin.fileno()
        except (ValueError, io.UnsupportedOperation):
            return self

        if not os.isatty(standard_input_fd):
            return self

        self._standard_input_fd = standard_input_fd
        self._saved_terminal_attributes = termios.tcgetattr(standard_input_fd)
        tty.setcbreak(standard_input_fd)

        return self

    def __exit__(self, _exc_type, _exc, _traceback) -> None:
        if self._standard_input_fd is None or self._saved_terminal_attributes is None:
            return

        termios.tcsetattr(
            self._standard_input_fd,
            termios.TCSADRAIN,
            self._saved_terminal_attributes)
        self._standard_input_fd = None
        self._saved_terminal_attributes = None

    def read_key(self, timeout_seconds: float) -> str | None:
        """Wait for a key; None on timeout or when stdin is not a TTY."""

        if not self._terminal_ready():
            return None

        assert self._standard_input_fd is not None
        ready_fds, _, _ = select.select(
            [self._standard_input_fd],
            [],
            [],
            timeout_seconds)
        if not ready_fds:
            return None

        logical_key_name = read_tty_key_from_ready_fd(self._standard_input_fd)

        return _map_tty_key_result(logical_key_name)


@contextlib.contextmanager
def navigation_keyboard_session():
    """Context manager that keeps stdin in cbreak for repeated key polls."""

    session = NavigationKeyboardSession()
    with session:
        yield session


def read_navigation_key(timeout_seconds: float) -> str | None:
    """Wait for a key and return a logical name, or None on timeout.

    Returns: up, down, left, right, space, enter, quit, screenshot,
    NAVIGATION_KEY_UNRECOGNIZED when input was read but not mapped, or None on timeout.
    """

    with navigation_keyboard_session() as session:
        return session.read_key(timeout_seconds)


def restore_terminal_for_line_input(standard_input_fd: int) -> None:
    """Return stdin to cooked mode with echo for pasted or line-oriented input."""

    try:
        attributes = termios.tcgetattr(standard_input_fd)
    except termios.error:
        return

    local_mode = attributes[3]
    local_mode |= termios.ECHO | termios.ICANON | termios.ISIG
    attributes[3] = local_mode
    termios.tcsetattr(standard_input_fd, termios.TCSADRAIN, attributes)


def wait_with_raw_keyboard(timeout_seconds: float, handler) -> None:
    """Call handler(key_name) once when a key arrives, or handler(None) on timeout."""

    key_name = read_navigation_key(timeout_seconds)
    handler(key_name)


def poll_escape_quit_key() -> bool:
    """Return True when Escape is pressed (single non-blocking poll on a TTY)."""

    key_name = read_navigation_key(0.0)

    return key_name == "quit"