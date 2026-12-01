"""Tests for TTY navigation key decoding."""

import os
import select
import sys

import fbk.console.input


def test_read_navigation_key_non_tty_returns_none(monkeypatch):
    monkeypatch.setattr(os, "isatty", lambda _fd: False)

    result = fbk.console.input.read_navigation_key(0.01)

    assert result is None


def test_read_navigation_key_screenshot(monkeypatch):
    key_bytes = [b"s"]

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
        return key_bytes.pop(0)

    monkeypatch.setattr(os, "isatty", fake_isatty)
    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(os, "read", fake_read)
    monkeypatch.setattr(sys.stdin, "fileno", lambda: 0)
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setraw)

    result = fbk.console.input.read_navigation_key(1.0)

    assert result == "screenshot"