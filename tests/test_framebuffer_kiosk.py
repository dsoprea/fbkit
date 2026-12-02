"""Tests for fbk.framebuffer.kiosk."""

import contextlib
import unittest
import unittest.mock

import fbk.framebuffer.kiosk


class TestFramebufferKiosk(unittest.TestCase):
    def test_closes_device_on_exit(self):
        mock_device = unittest.mock.MagicMock()

        with unittest.mock.patch(
                "fbk.framebuffer.kiosk.framebuffer.linux_backend."
                "LinuxFramebufferBackend"):
            with unittest.mock.patch(
                    "fbk.framebuffer.kiosk.framebuffer.fb.Framebuffer",
                    return_value=mock_device):
                with unittest.mock.patch(
                        "fbk.framebuffer.kiosk.framebuffer.fb."
                        "require_framebuffer_api"):
                    with unittest.mock.patch(
                            "fbk.framebuffer.kiosk.fbk.console.session."
                            "console_show_session",
                            contextlib.nullcontext):
                        with unittest.mock.patch(
                                "fbk.framebuffer.kiosk.fbk.console.session."
                                "choose_cursor_tty_fd",
                                return_value=None):
                            with fbk.framebuffer.kiosk.framebuffer_kiosk("/dev/fb0"):
                                pass

        mock_device.close.assert_called_once()


if __name__ == "__main__":
    unittest.main()