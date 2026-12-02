"""lfb_image_show — display one image on a Linux framebuffer device."""

import argparse
import os
import sys
import termios
import tty

import fbk.config.entrypoint.lfb_image_show
import fbk.console.keepalive
import fbk.framebuffer.kiosk
import fbk.image.helper


def _poll_any_key(timeout: float) -> bool | None:
    """Wait up to timeout for a key; return True if pressed, else None."""

    standard_input_fd = sys.stdin.fileno()

    if not os.isatty(standard_input_fd):
        if timeout > 0:
            import time
            time.sleep(timeout)
        return None

    import select

    ready, _, _ = select.select([standard_input_fd], [], [], timeout)
    if not ready:
        return None

    saved_terminal_attributes = termios.tcgetattr(sys.stdin)

    try:
        tty.setraw(standard_input_fd)
        os.read(standard_input_fd, 1)
        return True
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

    image_path = argument_namespace.image_filepath

    with fbk.framebuffer.kiosk.framebuffer_kiosk(
            argument_namespace.device_filepath) as device:
        fbk.image.helper.display_image(device, image_path)

        def redraw() -> None:
            fbk.image.helper.display_image(device, image_path)

        fbk.console.keepalive.wait_with_keepalive(
            device,
            redraw,
            _poll_any_key,
            float("inf"))


if __name__ == "__main__":
    raise SystemExit(main())