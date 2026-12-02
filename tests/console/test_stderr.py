"""stderr TTY detection."""

import os
import sys

import fbk.console.stderr


def test_stderr_is_interactive_tty_when_fileno_unavailable(monkeypatch):
    class BrokenStderr:
        def fileno(self):
            raise ValueError("no fd")

    assert fbk.console.stderr.stderr_is_interactive_tty(BrokenStderr()) is False


def test_stderr_is_interactive_tty_when_isatty_raises(monkeypatch):
    def fake_isatty(_file_descriptor):
        raise OSError("not a tty")

    monkeypatch.setattr(os, "isatty", fake_isatty)
    assert fbk.console.stderr.stderr_is_interactive_tty() is False


def test_write_line_safe_skips_interactive_tty(monkeypatch):
    written = []

    class FakeStream:
        def fileno(self):
            return 1

        def write(self, text):
            written.append(text)

        def flush(self):
            pass

    stream = FakeStream()
    monkeypatch.setattr(os, "isatty", lambda _fd: True)
    fbk.console.stderr.write_line_safe("hidden", stream=stream)
    assert written == []


def test_write_line_safe_writes_when_not_tty(monkeypatch):
    written = []

    class FakeStream:
        def fileno(self):
            return 1

        def write(self, text):
            written.append(text)

        def flush(self):
            pass

    stream = FakeStream()
    monkeypatch.setattr(os, "isatty", lambda _fd: False)
    fbk.console.stderr.write_line_safe("visible", stream=stream)
    assert written == ["visible\n"]

