"""Tests for fbk.console.keepalive."""

import unittest
import unittest.mock

import fbk.console.keepalive


class TestWaitWithKeepalive(unittest.TestCase):
    def test_timeout_zero_delegates_to_poll_key(self):
        mock_fb = unittest.mock.MagicMock()
        poll = unittest.mock.MagicMock(return_value="done")

        result = fbk.console.keepalive.wait_with_keepalive(
            mock_fb,
            unittest.mock.MagicMock(),
            poll,
            0.0,
        )

        self.assertEqual(result, "done")
        poll.assert_called_once_with(0.0)
        mock_fb.sync_geometry.assert_not_called()

    def test_keepalive_redraws_and_returns_key(self):
        mock_fb = unittest.mock.MagicMock()
        redraw = unittest.mock.MagicMock()
        poll = unittest.mock.MagicMock(side_effect=[None, "x"])

        with unittest.mock.patch("time.monotonic", side_effect=[0.0, 0.0, 3.0]):
            result = fbk.console.keepalive.wait_with_keepalive(
                mock_fb,
                redraw,
                poll,
                10.0,
                keepalive_seconds=2.0,
            )

        self.assertEqual(result, "x")
        self.assertEqual(redraw.call_count, 2)
        mock_fb.sync_geometry.assert_called()


if __name__ == "__main__":
    unittest.main()