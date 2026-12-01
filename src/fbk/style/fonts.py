"""Load a sans font for framebuffer rendering."""

import os

import PIL.ImageFont

_FONT_FILENAME_REGULAR = "DejaVuSans.ttf"
_FONT_FILENAME_BOLD = "DejaVuSans-Bold.ttf"
_FONT_DIRECTORY_CANDIDATES = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/TTF",
    "/usr/share/fonts/dejavu",
)


def _candidate_filepaths(font_filename: str) -> list[str]:
    return [os.path.join(directory, font_filename) for directory in _FONT_DIRECTORY_CANDIDATES]


def load_ui_font(size_pixels: int) -> PIL.ImageFont.FreeTypeFont | PIL.ImageFont.ImageFont:
    """Return a TrueType font when available, else the default bitmap font."""

    for font_filepath in _candidate_filepaths(_FONT_FILENAME_REGULAR):
        if os.path.isfile(font_filepath):
            return PIL.ImageFont.truetype(font_filepath, size_pixels)

    return PIL.ImageFont.load_default()


def load_ui_font_bold(size_pixels: int) -> PIL.ImageFont.FreeTypeFont | PIL.ImageFont.ImageFont:
    """Return bold TrueType when available, else regular UI font or default bitmap."""

    for font_filepath in _candidate_filepaths(_FONT_FILENAME_BOLD):
        if os.path.isfile(font_filepath):
            return PIL.ImageFont.truetype(font_filepath, size_pixels)

    return load_ui_font(size_pixels)