"""TTY cursor and blanking helpers."""

import fbk.console.session


def test_set_tty_cursor_visible_writes_sequence(monkeypatch):
    written = []

    def fake_write(_fd, data):
        written.append(data)

    monkeypatch.setattr(fbk.console.session.os, "write", fake_write)

    fbk.console.session.set_tty_cursor_visible(1, visible=False)
    fbk.console.session.set_tty_cursor_visible(1, visible=True)

    assert written[0] == b"\x1b[?25l"
    assert written[1] == b"\x1b[?25h"


def test_choose_cursor_tty_fd_returns_none_when_not_tty(monkeypatch):
    import sys

    class FakeStream:
        def fileno(self):
            raise ValueError("no fd")

    monkeypatch.setattr(sys, "stdout", FakeStream())
    monkeypatch.setattr(sys, "stderr", FakeStream())

    assert fbk.console.session.choose_cursor_tty_fd() is None