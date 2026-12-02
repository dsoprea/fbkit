"""Tests for lfb_image_show entrypoint."""

import contextlib
import unittest
import unittest.mock

import fbk.entrypoint.lfb_image_show


class TestPollAnyKey(unittest.TestCase):
    def test_non_tty_returns_none_after_timeout(self):
        with unittest.mock.patch("os.isatty", return_value=False):
            with unittest.mock.patch("time.sleep") as mock_sleep:
                result = fbk.entrypoint.lfb_image_show._poll_any_key(1.0)
        self.assertIsNone(result)
        mock_sleep.assert_called_once_with(1.0)

    def test_tty_uses_raw_mode_when_ready(self):
        with unittest.mock.patch("os.isatty", return_value=True):
            with unittest.mock.patch("select.select", return_value=([0], [], [])):
                with unittest.mock.patch("termios.tcgetattr", return_value=[]):
                    with unittest.mock.patch("termios.tcsetattr") as mock_restore:
                        with unittest.mock.patch("tty.setraw"):
                            with unittest.mock.patch("os.read", return_value=b"a"):
                                result = fbk.entrypoint.lfb_image_show._poll_any_key(1.0)
        self.assertTrue(result)
        mock_restore.assert_called_once()


class TestLfbImageShowMain(unittest.TestCase):
    def test_displays_image_and_waits_with_keepalive(self):
        mock_device = unittest.mock.MagicMock()

        @contextlib.contextmanager
        def fake_kiosk(_device_filepath):
            yield mock_device

        with unittest.mock.patch(
                "sys.argv",
                ["lfb_image_show", "/dev/fb0", "/path/to/image.jpg"]):
            with unittest.mock.patch(
                    "fbk.framebuffer.kiosk.framebuffer_kiosk",
                    side_effect=fake_kiosk):
                with unittest.mock.patch(
                        "fbk.image.helper.display_image") as mock_display_image:
                    with unittest.mock.patch(
                            "fbk.console.keepalive.wait_with_keepalive") as mock_wait:
                        fbk.entrypoint.lfb_image_show.main()

        self.assertEqual(mock_display_image.call_count, 1)
        mock_display_image.assert_called_with(
            mock_device,
            "/path/to/image.jpg")
        mock_wait.assert_called_once()
        call_args = mock_wait.call_args[0]
        self.assertIs(call_args[0], mock_device)
        self.assertEqual(call_args[3], float("inf"))


if __name__ == "__main__":
    unittest.main()