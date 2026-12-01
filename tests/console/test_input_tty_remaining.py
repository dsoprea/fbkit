"""Cover remaining navigation key branches."""

import fbk.console.input


def _patch_reads(monkeypatch, chunks):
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

    remaining = list(chunks)

    def fake_read(_fd, count):
        return remaining.pop(0)

    monkeypatch.setattr(os, "isatty", fake_isatty)
    monkeypatch.setattr(select, "select", fake_select)
    monkeypatch.setattr(os, "read", fake_read)
    monkeypatch.setattr(sys.stdin, "fileno", lambda: 0)
    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.tty, "setcbreak", fake_setraw)


def test_read_navigation_key_down_left_right_space(monkeypatch):
    _patch_reads(monkeypatch, [b"\x1b", b"[", b"B"])
    assert fbk.console.input.read_navigation_key(1.0) == "down"

    _patch_reads(monkeypatch, [b"\x1b", b"[", b"D"])
    assert fbk.console.input.read_navigation_key(1.0) == "left"

    _patch_reads(monkeypatch, [b"\x1b", b"[", b"C"])
    assert fbk.console.input.read_navigation_key(1.0) == "right"

    _patch_reads(monkeypatch, [b" "])
    assert fbk.console.input.read_navigation_key(1.0) == "space"