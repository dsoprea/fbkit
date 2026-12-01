"""Footer gutter overlay for slideshow-style framebuffer display."""

import datetime
import os

import PIL.Image
import PIL.ImageDraw
import PIL.ImageFont

import lfb.image.exif as exif

# Padding in pixels between label text and the screen edges.
_OVERLAY_PADDING = 10

# Vertical padding inside the slideshow footer gutter above and below the label text.
_GUTTER_VERTICAL_PADDING = 8

# Separator placed between filename, optional model, and optional timestamp in the gutter.
_GUTTER_SEGMENT_GAP = "    "

# Font size for gutter labels, and candidate system font paths to try in order.
_OVERLAY_FONT_SIZE = 20
_OVERLAY_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/usr/share/fonts/dejavu/DejaVuSans.ttf",
]


def _load_font() -> PIL.ImageFont.FreeTypeFont | PIL.ImageFont.ImageFont:
    # Try each candidate path and return the first truetype font that loads.
    for font_path in _OVERLAY_FONT_CANDIDATES:
        try:
            return PIL.ImageFont.truetype(font_path, _OVERLAY_FONT_SIZE)
        except (IOError, OSError):
            continue
    # Fall back to the built-in bitmap font if no truetype font is available.
    return PIL.ImageFont.load_default()


def _format_mtime_gutter_timestamp(path: str) -> str:
    """Return the file mtime formatted like EXIF, with an (MTIME) suffix."""

    mtime_seconds = os.path.getmtime(path)
    mtime_local = datetime.datetime.fromtimestamp(mtime_seconds)
    formatted = mtime_local.strftime("%Y:%m:%d %H:%M:%S")

    return "{formatted} (MTIME)".format(formatted=formatted)


def _measure_text_height(font: PIL.ImageFont.FreeTypeFont | PIL.ImageFont.ImageFont) -> int:
    # Use a representative string so ascenders and descenders set the gutter height.
    probe = PIL.ImageDraw.Draw(PIL.Image.new("RGB", (1, 1)))
    bbox = probe.textbbox((0, 0), "Mg", font=font)
    return bbox[3] - bbox[1]


def _draw_white_outlined_text(
    draw: PIL.ImageDraw.ImageDraw,
    x: int,
    y: int,
    text: str,
    font: PIL.ImageFont.FreeTypeFont | PIL.ImageFont.ImageFont,
) -> None:
    # Draw a dark outline around each character for legibility on any background.
    for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        draw.text((x + dx, y + dy), text, font=font, fill=(0, 0, 0))

    # Draw the white foreground text.
    draw.text((x, y), text, font=font, fill=(255, 255, 255))


def compute_slideshow_gutter_height(screen_height: int) -> int:
    """Return pixel height reserved for the footer gutter on the given screen."""

    font = _load_font()
    gutter_height = _measure_text_height(font) + 2 * _GUTTER_VERTICAL_PADDING
    gutter_height = min(gutter_height, max(1, screen_height - 1))

    return gutter_height


def resolve_gutter_timestamp_model(
    path: str,
    img: PIL.Image.Image,
) -> tuple[str | None, str | None]:
    """Return timestamp and model strings for the gutter line, with mtime fallback."""

    timestamp, model = exif._extract_exif_timestamp_model(img)

    # When EXIF has no capture time, show the file mtime instead.
    if not timestamp:
        timestamp = _format_mtime_gutter_timestamp(path)

    return timestamp, model


def _draw_slideshow_gutter(
    img: PIL.Image.Image,
    gutter_top_y: int,
    path: str,
    timestamp: str | None,
    model: str | None,
) -> PIL.Image.Image:
    draw = PIL.ImageDraw.Draw(img)
    font = _load_font()

    # Fill the footer band so it reads as a distinct strip below the photo.
    draw.rectangle([0, gutter_top_y, img.width, img.height], fill=(32, 32, 32))

    # Build one line: basename, then optional model, then optional timestamp.
    segments: list[str] = [os.path.basename(path)]
    if model:
        segments.append(model)
    if timestamp:
        segments.append(timestamp)
    line = _GUTTER_SEGMENT_GAP.join(segments)

    # Vertically centre the label within the gutter.
    bbox = draw.textbbox((0, 0), line, font=font)
    text_h = bbox[3] - bbox[1]
    x = _OVERLAY_PADDING
    y = gutter_top_y + max(0, (img.height - gutter_top_y - text_h) // 2)

    _draw_white_outlined_text(draw, x, y, line, font)

    return img


def apply_slideshow_gutter(
    content_image: PIL.Image.Image,
    screen_width: int,
    screen_height: int,
    gutter_top_y: int,
    path: str,
    timestamp: str | None,
    model: str | None,
) -> PIL.Image.Image:
    """Paste content into a full-screen canvas and draw the footer gutter."""

    canvas = PIL.Image.new("RGB", (screen_width, screen_height), (0, 0, 0))
    canvas.paste(content_image, (0, 0))

    return _draw_slideshow_gutter(canvas, gutter_top_y, path, timestamp, model)