"""lfb_image_show — display one image on a Linux framebuffer device."""

import argparse
import os
import sys
import termios
import tty

import framebuffer.fb
import framebuffer.linux_backend
import fbk.config.entrypoint.lfb_image_show
import fbk.image.helper


def _wait_for_any_key() -> None:
    """Block until the operator presses any key on stdin."""
    standard_input_fd = sys.stdin.fileno()

    if not os.isatty(standard_input_fd):
        sys.stdin.read(1)

        return

    saved_terminal_attributes = termios.tcgetattr(sys.stdin)

    try:
        tty.setraw(standard_input_fd)
        os.read(standard_input_fd, 1)
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, saved_terminal_attributes)


def main() -> None:
    """Open the framebuffer, show the image, and wait for a key press."""

    parser = argparse.ArgumentParser(
        prog=fbk.config.entrypoint.lfb_image_show.PROG_NAME,
        description=(
            "Display an image file on a Linux framebuffer device. "
            "Press any key to exit."),
    )
    parser.add_argument(
        "device_filepath",
        help="Framebuffer device path (e.g. /dev/fb0)")
    parser.add_argument(
        "image_filepath",
        help="Path to the image file to display")

    argument_namespace = parser.parse_args()

    backend = \
        framebuffer.linux_backend.LinuxFramebufferBackend(
            argument_namespace.device_filepath)

    try:
        device = framebuffer.fb.Framebuffer(backend)

        fbk.image.helper.display_image(device, argument_namespace.image_filepath)

        # Hold the image until the operator dismisses it.
        _wait_for_any_key()
    finally:
        backend.close()


if __name__ == "__main__":
    raise SystemExit(main())