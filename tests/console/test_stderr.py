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

