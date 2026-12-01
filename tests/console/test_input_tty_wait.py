"""wait_with_raw_keyboard delegates to handler."""

import fbk.console.input


def test_wait_with_raw_keyboard_invokes_handler(monkeypatch):
    monkeypatch.setattr(fbk.console.input, "read_navigation_key", lambda _t: "enter")
    received = []

    fbk.console.input.wait_with_raw_keyboard(0.5, lambda key: received.append(key))

    assert received == ["enter"]