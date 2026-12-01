"""Bottom-right status: last-update clock, loading spinner, or refresh countdown."""

import datetime
import math

import PIL.Image
import PIL.ImageDraw

import fbk.style.fonts

REFRESH_COUNTDOWN_LEAD_SECONDS = 10

PANEL_MARGIN_PIXELS = 12
PANEL_PADDING_PIXELS = 10
PANEL_CORNER_RADIUS = 8
PANEL_FILL_COLOR = (32, 33, 36)
PANEL_FILL_ALPHA = 0.58
PANEL_TEXT_COLOR = (255, 255, 255)
SPINNER_DIAMETER_PIXELS = 28
SPINNER_SEGMENT_COUNT = 8
SPINNER_LINE_WIDTH = 3
TIME_FONT_SIZE = 14
COUNTDOWN_FONT_SIZE = 13
SPINNER_GAP_ABOVE_TIME = 4
STATUS_BOX_HEIGHT_FRACTION = 0.14


def _text_dimensions(font, label: str) -> tuple[int, int]:
    if hasattr(font, "getbbox"):
        bbox = font.getbbox(label)
        return bbox[2] - bbox[0], bbox[3] - bbox[1]

    return len(label) * 8, TIME_FONT_SIZE


def format_last_updated_clock(last_updated: datetime.datetime) -> str:
    """Local time of last successful refresh as HH:MM:SS."""

    return last_updated.astimezone().strftime("%H:%M:%S")


def _draw_semitranslucent_rounded_panel(
        canvas: PIL.Image.Image,
        box: tuple[int, int, int, int],
        fill_rgb: tuple[int, int, int],
        alpha: float,
        radius: int) -> None:
    """Blend a rounded fill over existing pixels inside ``box``."""

    left, top, right, bottom = box
    width_pixels = right - left
    height_pixels = bottom - top
    if width_pixels < 1 or height_pixels < 1:
        return

    region = canvas.crop(box)
    fill_layer = PIL.Image.new("RGB", region.size, fill_rgb)
    blended = PIL.Image.blend(region, fill_layer, alpha)

    mask = PIL.Image.new("L", region.size, 0)
    mask_draw = PIL.ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle(
        (0, 0, width_pixels - 1, height_pixels - 1),
        radius=radius,
        fill=255)

    composite = PIL.Image.composite(blended, region, mask)
    canvas.paste(composite, box)


def _draw_spinner(
        draw: PIL.ImageDraw.ImageDraw,
        center_x: int,
        center_y: int,
        diameter: int,
        frame_index: int) -> None:
    """Eight-segment loading spinner centered at (center_x, center_y)."""

    radius = diameter // 2
    active_segment = frame_index % SPINNER_SEGMENT_COUNT

    for segment_index in range(SPINNER_SEGMENT_COUNT):
        angle = (segment_index / SPINNER_SEGMENT_COUNT) * 2 * math.pi - math.pi / 2
        arm_length = radius - 2
        end_x = center_x + int(math.cos(angle) * arm_length)
        end_y = center_y + int(math.sin(angle) * arm_length)

        if segment_index == active_segment:
            color = PANEL_TEXT_COLOR
            width = SPINNER_LINE_WIDTH
        else:
            color = (140, 142, 145)
            width = max(1, SPINNER_LINE_WIDTH - 1)

        draw.line(
            (center_x, center_y, end_x, end_y),
            fill=color,
            width=width)


def compose_refresh_status(
        base_image: PIL.Image.Image,
        last_updated: datetime.datetime,
        *,
        spinner_mode: str | None = None,
        countdown_seconds: int | None = None,
        spinner_frame: int = 0) -> PIL.Image.Image:
    """Draw bottom-right status: optional spinner or countdown above last-update time.

    ``spinner_mode`` may be ``None`` (clock only), ``\"loading\"``, or ``\"countdown\"``.
    """

    composed = base_image.copy()
    width_pixels, height_pixels = composed.size

    time_font = fbk.style.fonts.load_ui_font(TIME_FONT_SIZE)
    time_label = format_last_updated_clock(last_updated)

    show_loading_spinner = spinner_mode == "loading"
    show_countdown = (
        spinner_mode == "countdown" and countdown_seconds is not None)
    countdown_text = str(countdown_seconds) if show_countdown else None

    countdown_font = fbk.style.fonts.load_ui_font(COUNTDOWN_FONT_SIZE)

    time_width, time_height = _text_dimensions(time_font, time_label)
    top_row_extent_pixels = SPINNER_DIAMETER_PIXELS

    if show_loading_spinner or show_countdown:
        if show_countdown:
            assert countdown_text is not None
            countdown_width, countdown_height = _text_dimensions(
                countdown_font, countdown_text)
            top_row_extent_pixels = countdown_height
            panel_inner_width = max(
                time_width, countdown_width, SPINNER_DIAMETER_PIXELS)
        else:
            panel_inner_width = max(time_width, SPINNER_DIAMETER_PIXELS)

        content_height = (
            top_row_extent_pixels
            + SPINNER_GAP_ABOVE_TIME
            + time_height)
        panel_height = content_height + 2 * PANEL_PADDING_PIXELS
        max_panel_height = max(48, int(height_pixels * STATUS_BOX_HEIGHT_FRACTION))
        if show_countdown:
            max_panel_height = max(max_panel_height, panel_height)
        panel_height = min(panel_height, max_panel_height)
    else:
        panel_inner_width = time_width
        panel_height = time_height + 2 * PANEL_PADDING_PIXELS

    panel_width = panel_inner_width + 2 * PANEL_PADDING_PIXELS

    panel_right = width_pixels - PANEL_MARGIN_PIXELS
    panel_left = panel_right - panel_width
    panel_bottom = height_pixels - PANEL_MARGIN_PIXELS
    panel_top = panel_bottom - panel_height

    _draw_semitranslucent_rounded_panel(
        composed,
        (panel_left, panel_top, panel_right, panel_bottom),
        PANEL_FILL_COLOR,
        PANEL_FILL_ALPHA,
        PANEL_CORNER_RADIUS)

    draw = PIL.ImageDraw.Draw(composed)
    content_center_x = (panel_left + panel_right) // 2

    time_y = panel_bottom - PANEL_PADDING_PIXELS
    draw.text(
        (content_center_x, time_y),
        time_label,
        fill=PANEL_TEXT_COLOR,
        font=time_font,
        anchor="mb")

    top_row_center_y = (
        panel_top
        + PANEL_PADDING_PIXELS
        + top_row_extent_pixels // 2)

    if show_loading_spinner:
        _draw_spinner(
            draw,
            content_center_x,
            top_row_center_y,
            SPINNER_DIAMETER_PIXELS,
            spinner_frame)
    elif show_countdown:
        assert countdown_text is not None
        draw.text(
            (content_center_x, top_row_center_y),
            countdown_text,
            fill=PANEL_TEXT_COLOR,
            font=countdown_font,
            anchor="mm")

    return composed