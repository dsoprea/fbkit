"""Tests for lfb.image.helper."""

import datetime
import os
import tempfile
import unittest
import unittest.mock

import PIL.Image

import framebuffer.fb
import lfb.image.helper


def _make_fb(width: int = 800, height: int = 600, bpp: int = 32) -> tuple:
    """Return a Framebuffer backed by a mock platform backend."""
    mock_frame_buffer = unittest.mock.MagicMock()
    mock_backend = unittest.mock.MagicMock()
    mock_backend.width = width
    mock_backend.height = height
    mock_backend.bits_per_pixel = bpp

    def _write_frame(data: bytes) -> None:
        mock_frame_buffer.seek(0)
        mock_frame_buffer.write(data)

    mock_backend.write_frame = _write_frame
    fb = framebuffer.fb.Framebuffer(mock_backend)

    return fb, mock_frame_buffer


class TestDisplayImage(unittest.TestCase):
    def test_seeks_to_zero_before_write(self):
        # display_image must seek to offset 0 before writing so prior content is overwritten.
        fb, mock_frame_buffer = _make_fb(2, 2, 32)
        with unittest.mock.patch("PIL.Image.open", return_value=PIL.Image.new("RGB", (2, 2))):
            lfb.image.helper.display_image(fb, "/fake/image.jpg")
        mock_frame_buffer.seek.assert_called_once_with(0)

    def test_write_called_once(self):
        fb, mock_frame_buffer = _make_fb(2, 2, 32)
        with unittest.mock.patch("PIL.Image.open", return_value=PIL.Image.new("RGB", (2, 2))):
            lfb.image.helper.display_image(fb, "/fake/image.jpg")
        mock_frame_buffer.write.assert_called_once()

    def test_written_data_length_32bpp(self):
        # For a 4×3 screen at 32 bpp, exactly 48 bytes must be written.
        fb, mock_frame_buffer = _make_fb(4, 3, 32)
        with unittest.mock.patch("PIL.Image.open", return_value=PIL.Image.new("RGB", (4, 3))):
            lfb.image.helper.display_image(fb, "/fake/image.jpg")
        written = mock_frame_buffer.write.call_args[0][0]
        self.assertEqual(len(written), 48)

    def test_written_data_length_16bpp(self):
        # For a 4×3 screen at 16 bpp, exactly 24 bytes must be written.
        fb, mock_frame_buffer = _make_fb(4, 3, 16)
        with unittest.mock.patch("PIL.Image.open", return_value=PIL.Image.new("RGB", (4, 3))):
            lfb.image.helper.display_image(fb, "/fake/image.jpg")
        written = mock_frame_buffer.write.call_args[0][0]
        self.assertEqual(len(written), 24)

    def test_display_image_applies_exif_orientation(self):
        fb, _ = _make_fb(2, 2, 32)
        source_image = PIL.Image.new("RGB", (2, 2))

        with unittest.mock.patch("PIL.Image.open", return_value=source_image):
            with unittest.mock.patch(
                "lfb.image.exif._apply_exif_orientation",
                return_value=source_image,
            ) as apply_orientation:
                lfb.image.helper.display_image(fb, "/fake/image.jpg")

        apply_orientation.assert_called_once_with(source_image)

    def test_slideshow_gutter_uses_mtime_when_exif_timestamp_missing(self):
        fb, _ = _make_fb(320, 80, 32)
        lines: list[str] = []

        def _capture(_draw, _x, _y, text, _font):
            lines.append(text)

        mock_img = unittest.mock.MagicMock(spec=PIL.Image.Image)
        mock_img.getexif.return_value = {}
        mock_img.convert.return_value = PIL.Image.new("RGB", (320, 40))
        mock_img.thumbnail = unittest.mock.MagicMock()

        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as handle:
            image_path = handle.name

        try:
            expected_seconds = 1705320600.0
            os.utime(image_path, (expected_seconds, expected_seconds))
            expected_label = \
                datetime.datetime.fromtimestamp(expected_seconds).strftime("%Y:%m:%d %H:%M:%S")
            expected_label = "{expected_label} (MTIME)".format(expected_label=expected_label)

            with unittest.mock.patch("PIL.Image.open", return_value=mock_img):
                with unittest.mock.patch(
                    "lfb.image.exif._apply_exif_orientation",
                    side_effect=lambda image: image,
                ):
                    with unittest.mock.patch(
                        "lfb.image.gutter._draw_white_outlined_text",
                        side_effect=_capture,
                    ):
                        lfb.image.helper.display_image(
                            fb,
                            image_path,
                            slideshow_gutter=True,
                        )

            self.assertEqual(
                lines[-1],
                "{basename}    {expected_label}".format(
                    basename=os.path.basename(image_path),
                    expected_label=expected_label,
                ),
            )
        finally:
            os.remove(image_path)


if __name__ == "__main__":
    unittest.main()