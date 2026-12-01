"""Timeout and unknown key paths."""

import fbk.console.input


def test_read_tty_key_from_ready_fd_quit(monkeypatch):
    import os
    import select

    def fake_select(_read_fds, _write_fds, _timeout_fds, _timeout):
        if fake_select.call_count == 0:
            fake_select.call_count += 1

            return [_read_fds[0]], [], []

        return [], [], []

    fake_select.call_count = 0

    def fake_read(_fd, count):
        return b"\x1b"

    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(os, "read", fake_read)

    assert fbk.console.input.read_tty_key_from_ready_fd(0) == "quit"


def test_poll_escape_quit_key_true_when_quit(monkeypatch):
    monkeypatch.setattr(
        fbk.console.input,
        "read_navigation_key",
        lambda _timeout: "quit")

    assert fbk.console.input.poll_escape_quit_key() is True


def test_poll_escape_quit_key_false_on_other_keys(monkeypatch):
    monkeypatch.setattr(
        fbk.console.input,
        "read_navigation_key",
        lambda _timeout: "space")

    assert fbk.console.input.poll_escape_quit_key() is False


def test_read_navigation_key_timeout_returns_none(monkeypatch):
    import os
    import select
    import sys

    def fake_isatty(_file_descriptor):
        return True

    def fake_tcgetattr(_fd):
        return []

    def fake_setraw(_fd):
        return None

    def fake_tcsetattr(_fd, _when, _attributes):
        return None

    def fake_select(_read_fds, _write_fds, _timeout_fds, _timeout):
        return [], [], []

    monkeypatch.setattr(os, "isatty", fake_isatty)
    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(sys.stdin, "fileno", lambda: 0)
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setraw)

    assert fbk.console.input.read_navigation_key(0.01) is None


def test_read_navigation_key_unknown_returns_none(monkeypatch):
    import os
    import select
    import sys

    def fake_isatty(_file_descriptor):
        return True

    def fake_tcgetattr(_fd):
        return []

    def fake_setraw(_fd):
        return None

    def fake_tcsetattr(_fd, _when, _attributes):
        return None

    def fake_select(_read_fds, _write_fds, _timeout_fds, _timeout):
        return [_read_fds[0]], [], []

    def fake_read(_fd, count):
        return b"z"

    monkeypatch.setattr(os, "isatty", fake_isatty)
    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(os, "read", fake_read)
    monkeypatch.setattr(sys.stdin, "fileno", lambda: 0)
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setraw)

    assert fbk.console.input.read_navigation_key(1.0) == \
        fbk.console.input.NAVIGATION_KEY_UNRECOGNIZED


def test_navigation_keyboard_session_sets_cbreak_on_tty(monkeypatch):
    import os
    import sys

    stdin_fd = 3
    setcbreak_calls = []
    restore_calls = []

    class FakeStdin:
        def isatty(self):
            return True

        def fileno(self):
            return stdin_fd

    def fake_tcgetattr(_fd):
        return [0, 0, 0, 0, 0, 0]

    def fake_setcbreak(fd):
        setcbreak_calls.append(fd)

    def fake_tcsetattr(fd, _when, _attributes):
        restore_calls.append(fd)

    monkeypatch.setattr(os, "isatty", lambda fd: fd == stdin_fd)
    monkeypatch.setattr(fbk.console.input.sys, "stdin", FakeStdin())
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setcbreak)

    with fbk.console.input.navigation_keyboard_session():
        pass

    assert setcbreak_calls == [stdin_fd]
    assert restore_calls == [stdin_fd]