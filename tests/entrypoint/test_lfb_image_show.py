"""Tests for lfb_image_show entrypoint."""

import unittest
import unittest.mock

import fbk.entrypoint.lfb_image_show


class TestWaitForAnyKey(unittest.TestCase):
    def test_non_tty_reads_one_byte(self):
        mock_stdin = unittest.mock.MagicMock()
        mock_stdin.fileno.return_value = 0
        mock_stdin.read.return_value = "x"

        with unittest.mock.patch("os.isatty", return_value=False):
            with unittest.mock.patch(
                    "fbk.entrypoint.lfb_image_show.sys.stdin",
                    mock_stdin):
                fbk.entrypoint.lfb_image_show._wait_for_any_key()

        mock_stdin.read.assert_called_once_with(1)

    def test_tty_uses_raw_mode(self):
        with unittest.mock.patch("os.isatty", return_value=True):
            with unittest.mock.patch("termios.tcgetattr", return_value=[]):
                with unittest.mock.patch("termios.tcsetattr") as mock_restore:
                    with unittest.mock.patch("tty.setraw"):
                        with unittest.mock.patch("os.read", return_value=b"a"):
                            fbk.entrypoint.lfb_image_show._wait_for_any_key()

                        mock_restore.assert_called_once()


class TestLfbImageShowMain(unittest.TestCase):
    def test_displays_image_and_waits_for_key(self):
        mock_backend = unittest.mock.MagicMock()

        with unittest.mock.patch(
                "sys.argv",
                ["lfb_image_show", "/dev/fb0", "/path/to/image.jpg"]):
            with unittest.mock.patch(
                    "framebuffer.linux_backend.LinuxFramebufferBackend",
                    return_value=mock_backend):
                with unittest.mock.patch(
                        "framebuffer.fb.Framebuffer") as mock_framebuffer_cls:
                    mock_framebuffer = unittest.mock.MagicMock()
                    mock_framebuffer_cls.return_value = mock_framebuffer
                    with unittest.mock.patch(
                            "fbk.image.helper.display_image") as mock_display_image:
                        with unittest.mock.patch(
                                "fbk.entrypoint.lfb_image_show._wait_for_any_key") as mock_wait:
                            fbk.entrypoint.lfb_image_show.main()

        mock_backend.close.assert_called_once()
        mock_display_image.assert_called_once_with(
            mock_framebuffer,
            "/path/to/image.jpg")
        mock_wait.assert_called_once()


if __name__ == "__main__":
    unittest.main()