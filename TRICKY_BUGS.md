# Tricky bugs and platform traps

## Framebuffer: stdout or stderr on the console TTY blanks fb0

### Symptom

Image flashes, then the screen stays black for seconds or minutes until the next `write_image`.

### Root cause

On a Linux console that shares the VT with `/dev/fb0`, writing to **stdout or stderr** can make the kernel repaint the text console over the mmap'd framebuffer. If nothing redraws afterward, the screen stays black.

### Fix

Use [`fbk.console.stderr.write_line_safe`](src/fbk/console/stderr.py) or check [`stream_is_interactive_tty`](src/fbk/console/stderr.py). Redirect logs (`2>file`) when you need diagnostics on a kiosk host.

## VT screen blanking and long idle periods

### Symptom

Display goes black on a timer even when an image was shown correctly.

### Root cause

Linux VT blanking and lack of periodic redraw while waiting for input.

### Fix

Wrap the session with [`console_show_session`](src/fbk/console/session.py). While waiting, call [`wait_with_keepalive`](src/fbk/console/keepalive.py) so `sync_geometry` and redraw run every few seconds.

## HDMI mode change without mmap remap

### Symptom

After resolution changes, draws use stale width/height or `write_frame` raises `ValueError`.

### Root cause

Geometry is read at open time; the kernel updates sysfs when the mode changes.

### Fix

Call `Framebuffer.sync_geometry()` before redraw (the keepalive helper does this). See linux-framebuffer `LinuxFramebufferBackend.sync_geometry`.

## Stale editable `linux-framebuffer` install

### Symptom

`AttributeError: 'Framebuffer' object has no attribute 'sync_geometry'` or `'close'`.

### Root cause

Parent app bumped `vendor/framebuffer` but site-packages still has an old editable wheel.

### Fix

Re-run the parent install script or `pip install -U -e vendor/framebuffer`. Call `framebuffer.fb.require_framebuffer_api(device, "sync_geometry", "close")` at startup to fail fast.