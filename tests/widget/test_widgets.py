"""Tests for toast and countdown_spinner overlays."""

import datetime

import PIL.Image

import fbk.widget.countdown_spinner
import fbk.widget.toast


def test_compose_toast_message_preserves_size():
    base = PIL.Image.new("RGB", (100, 80), (255, 255, 255))
    composed = fbk.widget.toast.compose_toast_message(base, "Saved /tmp/test.png")

    assert composed.size == (100, 80)


def test_compose_refresh_status_preserves_size_and_mode():
    base = PIL.Image.new("RGB", (320, 240), (255, 255, 255))
    last_updated = datetime.datetime(2026, 11, 30, 14, 5, 7, tzinfo=datetime.timezone.utc)

    composed = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated)

    assert composed.size == base.size
    assert composed.mode == "RGB"


def test_compose_refresh_status_changes_bottom_right_pixels():
    base = PIL.Image.new("RGB", (320, 240), (255, 255, 255))
    last_updated = datetime.datetime(2026, 11, 30, 14, 5, 7, tzinfo=datetime.timezone.utc)

    composed = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated)

    assert base.getpixel((300, 220)) == (255, 255, 255)
    assert composed.getpixel((300, 220)) != (255, 255, 255)


def test_compose_refresh_status_time_only_shorter_than_countdown():
    base = PIL.Image.new("RGB", (400, 300), (255, 255, 255))
    last_updated = datetime.datetime(2026, 11, 30, 12, 0, 0, tzinfo=datetime.timezone.utc)

    time_only = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated)
    countdown = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="countdown",
        countdown_seconds=3,
        spinner_frame=0)

    def status_pixel_count(image: PIL.Image.Image) -> int:
        region = image.crop((
            image.width - 120,
            image.height - 80,
            image.width,
            image.height))
        background = (255, 255, 255)

        pixels = region.tobytes()
        pixel_stride = 3
        count = 0

        for offset in range(0, len(pixels), pixel_stride):
            if pixels[offset:offset + pixel_stride] != bytes(background):
                count += 1

        return count

    assert status_pixel_count(time_only) < status_pixel_count(countdown)


def test_compose_refresh_status_countdown_panel_not_taller_than_loading_spinner():
    base = PIL.Image.new("RGB", (400, 300), (255, 255, 255))
    last_updated = datetime.datetime(2026, 11, 30, 12, 0, 0, tzinfo=datetime.timezone.utc)

    def panel_top_y(image: PIL.Image.Image) -> int:
        region = image.crop((
            image.width - 120,
            image.height - 120,
            image.width,
            image.height))
        background = bytes((255, 255, 255))

        for row_index in range(region.height):
            for column_index in range(region.width):
                offset = (row_index * region.width + column_index) * 3
                if region.tobytes()[offset:offset + 3] != background:
                    return image.height - 120 + row_index

        raise AssertionError("status panel not found")

    loading = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="loading",
        spinner_frame=0)
    countdown = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="countdown",
        countdown_seconds=5,
        spinner_frame=0)

    assert panel_top_y(countdown) >= panel_top_y(loading)


def test_compose_refresh_status_countdown_differs_from_time_only():
    base = PIL.Image.new("RGB", (320, 240), (200, 210, 220))
    last_updated = datetime.datetime(2026, 11, 30, 9, 0, 0, tzinfo=datetime.timezone.utc)

    time_only = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated)
    countdown = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="countdown",
        countdown_seconds=5,
        spinner_frame=2)

    assert time_only.size == countdown.size
    assert time_only.tobytes() != countdown.tobytes()


def test_compose_refresh_status_countdown_ignores_spinner_frame():
    base = PIL.Image.new("RGB", (320, 240), (200, 210, 220))
    last_updated = datetime.datetime(2026, 11, 30, 9, 0, 0, tzinfo=datetime.timezone.utc)

    frame_a = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="countdown",
        countdown_seconds=5,
        spinner_frame=0)
    frame_b = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="countdown",
        countdown_seconds=5,
        spinner_frame=3)

    assert frame_a.tobytes() == frame_b.tobytes()


def test_compose_refresh_status_loading_spinner_animates_with_frame():
    base = PIL.Image.new("RGB", (320, 240), (200, 210, 220))
    last_updated = datetime.datetime(2026, 11, 30, 9, 0, 0, tzinfo=datetime.timezone.utc)

    frame_a = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="loading",
        spinner_frame=0)
    frame_b = fbk.widget.countdown_spinner.compose_refresh_status(
        base,
        last_updated,
        spinner_mode="loading",
        spinner_frame=3)

    assert frame_a.tobytes() != frame_b.tobytes()


def test_format_last_updated_clock_local_hms():
    instant = datetime.datetime(2026, 6, 15, 18, 4, 3, tzinfo=datetime.timezone.utc)
    local = instant.astimezone()
    expected = local.strftime("%H:%M:%S")

    assert \
        fbk.widget.countdown_spinner.format_last_updated_clock(instant) == expected

