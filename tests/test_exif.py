"""Tests for lfb.image.exif."""

import os
import tempfile
import unittest
import unittest.mock

import numpy
import PIL.Image

import lfb.image.exif


class TestApplyExifOrientation(unittest.TestCase):
    def test_rotates_landscape_pixels_to_portrait_for_orientation_6(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            image_path = os.path.join(temporary_directory, "oriented.jpg")
            source_image = PIL.Image.new("RGB", (40, 20), (255, 0, 0))
            exif = source_image.getexif()
            exif[274] = 6
            source_image.save(image_path, exif=exif)

            loaded_image = PIL.Image.open(image_path)
            corrected_image = lfb.image.exif._apply_exif_orientation(loaded_image)

            self.assertEqual(corrected_image.size, (20, 40))

    def test_leaves_normal_orientation_unchanged(self):
        image = PIL.Image.new("RGB", (40, 20), (0, 255, 0))
        corrected_image = lfb.image.exif._apply_exif_orientation(image)

        self.assertEqual(corrected_image.size, (40, 20))

    def test_applies_exif_when_orientation_tag_is_a_string(self):
        image = PIL.Image.new("RGB", (80, 40), (20, 60, 120))
        fake_exif = {274: "8"}

        with unittest.mock.patch.object(image, "getexif", return_value=fake_exif):
            corrected_image = lfb.image.exif._apply_exif_orientation(image)

        self.assertEqual(corrected_image.size, (40, 80))

    def test_rotates_sample_orientation_8_jpeg_by_negative_ninety_degrees(self):
        sample_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "..",
            "framebuffer",
            "85e172567e404bec90da8876c8027e2e1d3bb751.jpg",
        )
        if not os.path.isfile(sample_path):
            self.skipTest("sample orientation JPEG is not present")

        loaded_image = PIL.Image.open(sample_path)
        corrected_image = lfb.image.exif._apply_exif_orientation(loaded_image)
        manual_rotation = loaded_image.rotate(90, expand=True)

        self.assertEqual(corrected_image.size, (614, 1094))
        self.assertTrue(
            numpy.array_equal(numpy.array(corrected_image), numpy.array(manual_rotation)),
        )


class TestExtractExifTimestampModel(unittest.TestCase):
    def _make_img(self, exif_dict: dict) -> PIL.Image.Image:
        # Return a mock image whose getexif() returns the given dict.
        img = unittest.mock.MagicMock(spec=PIL.Image.Image)
        img.getexif.return_value = exif_dict
        return img

    def test_returns_both_when_present(self):
        img = self._make_img({36867: "2024:01:15 10:30:00", 272: "Canon EOS R5"})
        timestamp, model = lfb.image.exif._extract_exif_timestamp_model(img)
        self.assertEqual(timestamp, "2024:01:15 10:30:00")
        self.assertEqual(model, "Canon EOS R5")

    def test_timestamp_only(self):
        img = self._make_img({36867: "2024:01:15 10:30:00"})
        timestamp, model = lfb.image.exif._extract_exif_timestamp_model(img)
        self.assertEqual(timestamp, "2024:01:15 10:30:00")
        self.assertIsNone(model)

    def test_model_only(self):
        img = self._make_img({272: "Nikon Z9"})
        timestamp, model = lfb.image.exif._extract_exif_timestamp_model(img)
        self.assertIsNone(timestamp)
        self.assertEqual(model, "Nikon Z9")

    def test_falls_back_to_datetime_when_original_absent(self):
        img = self._make_img({306: "2024:06:01 08:00:00"})
        timestamp, model = lfb.image.exif._extract_exif_timestamp_model(img)
        self.assertEqual(timestamp, "2024:06:01 08:00:00")
        self.assertIsNone(model)

    def test_getexif_exception_returns_none_tuple(self):
        img = unittest.mock.MagicMock(spec=PIL.Image.Image)
        img.getexif.side_effect = Exception("no exif")
        timestamp, model = lfb.image.exif._extract_exif_timestamp_model(img)
        self.assertIsNone(timestamp)
        self.assertIsNone(model)


if __name__ == "__main__":
    unittest.main()