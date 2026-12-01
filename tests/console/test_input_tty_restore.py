"""Tests for restoring cooked terminal mode after cbreak waits."""

import fbk.console.input


def test_restore_terminal_for_line_input_enables_echo_and_canonical(monkeypatch):
    setattr_calls = []

    def fake_tcgetattr(_fd):
        return [0, 1, 2, 0, 4, 5]

    def fake_tcsetattr(_fd, _when, attributes):
        setattr_calls.append(attributes)

    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)
    monkeypatch.setattr(fbk.console.input.termios, "tcsetattr", fake_tcsetattr)
    monkeypatch.setattr(fbk.console.input.termios, "ECHO", 8)
    monkeypatch.setattr(fbk.console.input.termios, "ICANON", 2)
    monkeypatch.setattr(fbk.console.input.termios, "ISIG", 1)
    monkeypatch.setattr(fbk.console.input.termios, "TCSADRAIN", 0)

    fbk.console.input.restore_terminal_for_line_input(0)

    assert len(setattr_calls) == 1
    assert setattr_calls[0][3] & (8 | 2 | 1) == (8 | 2 | 1)


def test_restore_terminal_for_line_input_ignores_ioctl_errors(monkeypatch):
    def fake_tcgetattr(_fd):
        raise fbk.console.input.termios.error(25, "Inappropriate ioctl for device")

    monkeypatch.setattr(fbk.console.input.termios, "tcgetattr", fake_tcgetattr)

    fbk.console.input.restore_terminal_for_line_input(0)