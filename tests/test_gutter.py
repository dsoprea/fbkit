"""Tests for fbk.image.gutter."""

import datetime
import os
import tempfile
import unittest
import unittest.mock

import PIL.Image

import fbk.image.gutter


class TestFormatMtimeGutterTimestamp(unittest.TestCase):
    def test_formats_mtime_like_exif_with_suffix(self):
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as handle:
            image_path = handle.name

        try:
            expected_seconds = 1705320600.0
            os.utime(image_path, (expected_seconds, expected_seconds))
            expected_label = \
                datetime.datetime.fromtimestamp(expected_seconds).strftime("%Y:%m:%d %H:%M:%S")
            expected_label = "{expected_label} (MTIME)".format(expected_label=expected_label)
            self.assertEqual(
                fbk.image.gutter._format_mtime_gutter_timestamp(image_path),
                expected_label,
            )
        finally:
            os.remove(image_path)


class TestSlideshowGutterLine(unittest.TestCase):
    def test_joins_basename_model_timestamp_in_that_order(self):
        lines: list[str] = []

        def _capture(_draw, _x, _y, text, _font):
            lines.append(text)

        img = PIL.Image.new("RGB", (320, 80))
        with unittest.mock.patch(
            "fbk.image.gutter._draw_white_outlined_text",
            side_effect=_capture,
        ):
            fbk.image.gutter._draw_slideshow_gutter(
                img,
                40,
                "/photos/vacation/beach.jpg",
                "2024:07:04 12:00:00",
                "RICOH GR III",
            )
        self.assertEqual(lines[-1], "beach.jpg    RICOH GR III    2024:07:04 12:00:00")

    def test_shows_mtime_suffix_when_no_exif_timestamp(self):
        lines: list[str] = []

        def _capture(_draw, _x, _y, text, _font):
            lines.append(text)

        img = PIL.Image.new("RGB", (320, 80))
        with unittest.mock.patch(
            "fbk.image.gutter._draw_white_outlined_text",
            side_effect=_capture,
        ):
            fbk.image.gutter._draw_slideshow_gutter(
                img,
                40,
                "/photos/vacation/beach.jpg",
                "2024:07:04 12:00:00 (MTIME)",
                None,
            )
        self.assertEqual(lines[-1], "beach.jpg    2024:07:04 12:00:00 (MTIME)")


if __name__ == "__main__":
    unittest.main()