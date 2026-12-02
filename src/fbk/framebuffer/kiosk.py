"""Open a Linux framebuffer with VT kiosk console settings."""

import contextlib

import framebuffer.fb
import framebuffer.linux_backend
import fbk.console.session


@contextlib.contextmanager
def framebuffer_kiosk(device_filepath: str):
    """Yield a Framebuffer with console_show_session and close() on exit."""

    cursor_tty_fd = fbk.console.session.choose_cursor_tty_fd()
    backend = \
        framebuffer.linux_backend.LinuxFramebufferBackend(device_filepath)
    device = framebuffer.fb.Framebuffer(backend)
    framebuffer.fb.require_framebuffer_api(device, "sync_geometry", "close")
    try:
        with fbk.console.session.console_show_session(cursor_tty_fd):
            yield device
    finally:
        device.close()