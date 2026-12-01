"""Additional navigation key decoding tests."""

import fbk.console.input


def _patch_tty_read(monkeypatch, key_bytes):
    import os
    import select
    import sys

    def fake_isatty(_file_descriptor):
        return True

    def fake_tcgetattr(_fd):
        return []

    def fake_setcbreak(_fd):
        return None

    def fake_tcsetattr(_fd, _when, _attributes):
        return None

    def fake_select(_read_fds, _write_fds, _timeout_fds, _timeout):
        return [_read_fds[0]], [], []

    remaining = list(key_bytes)

    def fake_read(_fd, count):
        return remaining.pop(0)

    monkeypatch.setattr(os, "isatty", fake_isatty)
    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(os, "read", fake_read)
    monkeypatch.setattr(sys.stdin, "fileno", lambda: 0)
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setcbreak)


def test_read_navigation_key_up(monkeypatch):
    _patch_tty_read(monkeypatch, [b"\x1b", b"[", b"A"])
    assert fbk.console.input.read_navigation_key(1.0) == "up"


def test_read_navigation_key_enter(monkeypatch):
    _patch_tty_read(monkeypatch, [b"\r"])
    assert fbk.console.input.read_navigation_key(1.0) == "enter"


def test_read_navigation_key_quit(monkeypatch):
    import os
    import select
    import sys

    select_calls = [0]

    def fake_select(_read_fds, _write_fds, _timeout_fds, _timeout):
        select_calls[0] += 1
        if select_calls[0] <= 2:
            return [_read_fds[0]], [], []

        return [], [], []

    def fake_isatty(_file_descriptor):
        return True

    def fake_tcgetattr(_fd):
        return []

    def fake_setcbreak(_fd):
        return None

    def fake_tcsetattr(_fd, _when, _attributes):
        return None

    def fake_read(_fd, count):
        return b"\x1b"

    monkeypatch.setattr(os, "isatty", fake_isatty)
    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(os, "read", fake_read)
    monkeypatch.setattr(sys.stdin, "fileno", lambda: 0)
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setcbreak)

    assert fbk.console.input.read_navigation_key(1.0) == "quit"