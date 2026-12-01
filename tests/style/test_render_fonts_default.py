"""Default bitmap font when DejaVu is absent."""

import fbk.style.fonts


def test_load_ui_font_falls_back_to_default(monkeypatch):
    monkeypatch.setattr(fbk.style.fonts.os.path, "isfile", lambda _path: False)

    loaded = fbk.style.fonts.load_ui_font(12)

    assert loaded is not None