"""Tests for lfb.image."""

import unittest

import numpy
import PIL.Image

import lfb.image

_VIEWPORT_WIDTH = 800
_VIEWPORT_HEIGHT = 600


class TestFitImage(unittest.TestCase):
    def test_output_is_screen_size(self):
        # Any input image must produce a canvas of exactly screen dimensions.
        img = PIL.Image.new("RGB", (1920, 1080))
        result = lfb.image.fit_image(img, _VIEWPORT_WIDTH, _VIEWPORT_HEIGHT)
        self.assertEqual(result.size, (_VIEWPORT_WIDTH, _VIEWPORT_HEIGHT))

    def test_wide_image_letterboxed(self):
        # A wider-than-screen image must be pillar/letterboxed with black rows.
        img = PIL.Image.new("RGB", (1600, 200), (255, 255, 255))
        result = lfb.image.fit_image(img, _VIEWPORT_WIDTH, _VIEWPORT_HEIGHT)
        arr = numpy.array(result)
        # Top row should be black padding.
        self.assertTrue(numpy.all(arr[0] == 0))

    def test_tall_image_pillarboxed(self):
        # A taller-than-screen image must be pillarboxed with black columns.
        img = PIL.Image.new("RGB", (100, 1200), (255, 255, 255))
        result = lfb.image.fit_image(img, _VIEWPORT_WIDTH, _VIEWPORT_HEIGHT)
        arr = numpy.array(result)
        # Left column should be black padding.
        self.assertTrue(numpy.all(arr[:, 0] == 0))

    def test_rgba_converted_to_rgb(self):
        # RGBA input must be converted to RGB before encoding.
        img = PIL.Image.new("RGBA", (800, 600), (255, 0, 0, 128))
        result = lfb.image.fit_image(img, _VIEWPORT_WIDTH, _VIEWPORT_HEIGHT)
        self.assertEqual(result.mode, "RGB")

    def test_exact_size_image_no_padding(self):
        # An image that exactly matches screen dimensions needs no padding.
        img = PIL.Image.new("RGB", (800, 600), (128, 64, 32))
        result = lfb.image.fit_image(img, _VIEWPORT_WIDTH, _VIEWPORT_HEIGHT)
        arr = numpy.array(result)
        self.assertTrue(numpy.all(arr == numpy.array([128, 64, 32])))


if __name__ == "__main__":
    unittest.main()