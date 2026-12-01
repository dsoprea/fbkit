"""Font loading when DejaVu is present."""

import os

import PIL.ImageFont

import fbk.style.fonts


def test_load_ui_font_uses_truetype_when_file_present(monkeypatch):
    default_font = PIL.ImageFont.load_default()

    def fake_isfile(filepath):
        return filepath.endswith("DejaVuSans.ttf")

    def fake_truetype(filepath, size_pixels):
        return default_font

    monkeypatch.setattr(os.path, "isfile", fake_isfile)
    monkeypatch.setattr(PIL.ImageFont, "truetype", fake_truetype)

    loaded = fbk.style.fonts.load_ui_font(14)

    assert loaded is default_font


def test_load_ui_font_bold_uses_truetype_when_file_present(monkeypatch):
    default_font = PIL.ImageFont.load_default()

    def fake_isfile(filepath):
        return filepath.endswith("DejaVuSans-Bold.ttf")

    def fake_truetype(filepath, size_pixels):
        return default_font

    monkeypatch.setattr(os.path, "isfile", fake_isfile)
    monkeypatch.setattr(PIL.ImageFont, "truetype", fake_truetype)

    loaded = fbk.style.fonts.load_ui_font_bold(14)

    assert loaded is default_font