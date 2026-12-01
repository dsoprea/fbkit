"""Screenshot confirmation toast overlay."""

import PIL.Image
import PIL.ImageDraw

import fbk.style.fonts

TOAST_BAR_HEIGHT_FRACTION = 0.08
TOAST_BACKGROUND = (32, 33, 36)
TOAST_TEXT_COLOR = (255, 255, 255)


def compose_toast_message(base_image: PIL.Image.Image, message: str) -> PIL.Image.Image:
    """Draw a bottom toast bar with the given message."""

    composed = base_image.copy()
    width_pixels, height_pixels = composed.size
    bar_height = max(32, int(height_pixels * TOAST_BAR_HEIGHT_FRACTION))
    draw = PIL.ImageDraw.Draw(composed)

    draw.rectangle(
        (0, height_pixels - bar_height, width_pixels, height_pixels),
        fill=TOAST_BACKGROUND)

    font_size = max(12, bar_height // 2)
    toast_font = fbk.style.fonts.load_ui_font(font_size)

    draw.text(
        (16, height_pixels - bar_height // 2),
        message,
        fill=TOAST_TEXT_COLOR,
        font=toast_font,
        anchor="lm")

    return composed