"""Unittest coverage for fbk.console.stderr write helpers."""

import os
import unittest
import unittest.mock

import fbk.console.stderr


class TestWriteLineSafe(unittest.TestCase):
    def test_skips_interactive_tty(self):
        written = []

        class FakeStream:
            def fileno(self):
                return 1

            def write(self, text):
                written.append(text)

            def flush(self):
                pass

        with unittest.mock.patch("os.isatty", return_value=True):
            fbk.console.stderr.write_line_safe("hidden", stream=FakeStream())
        self.assertEqual(written, [])

    def test_writes_when_not_tty(self):
        written = []

        class FakeStream:
            def fileno(self):
                return 1

            def write(self, text):
                written.append(text)

            def flush(self):
                pass

        with unittest.mock.patch("os.isatty", return_value=False):
            fbk.console.stderr.write_line_safe("visible", stream=FakeStream())
        self.assertEqual(written, ["visible", "\n"])


if __name__ == "__main__":
    unittest.main()