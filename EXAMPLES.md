# fbkit examples

`loadframebuffer` (`fbk`) bundles image display, console TTY helpers, fonts, and PIL overlays.
Install `linux-framebuffer` first, then `loadframebuffer`. See [README.md](README.md).

## Generic: minimal static image on fb0

```python
import framebuffer.fb
import framebuffer.linux_backend
import PIL.Image

backend = framebuffer.linux_backend.LinuxFramebufferBackend("/dev/fb0")
device = framebuffer.fb.Framebuffer(backend)
image = PIL.Image.new("RGB", (device.width, device.height), (40, 80, 120))
device.write_image(image)
device.close()
```

Optional: wrap the session with `fbk.console.session.console_show_session` on a console TTY
so the text cursor stays hidden and the screen does not blank.

## Generic: interactive kiosk loop

```python
import time
import framebuffer.fb
import framebuffer.linux_backend
import fbk.console.input
import fbk.console.session
import fbk.widget.countdown_spinner
import PIL.Image

backend = framebuffer.linux_backend.LinuxFramebufferBackend("/dev/fb0")
device = framebuffer.fb.Framebuffer(backend)
last_updated = time.time()

def build_frame():
    base = PIL.Image.new("RGB", (device.width, device.height), (32, 33, 36))
    # ... draw your content on base ...
    from datetime import datetime
    return fbk.widget.countdown_spinner.compose_refresh_status(
        base, datetime.datetime.now().astimezone())

cursor_tty_fd = fbk.console.session.choose_cursor_tty_fd()
with fbk.console.session.console_show_session(cursor_tty_fd):
    with fbk.console.input.navigation_keyboard_session() as keyboard:
        while True:
            device.write_image(build_frame())
            key_name = keyboard.read_key(5.0)
            if key_name == "quit":
                device.clear()
                break
device.close()
```

Keys come from `fbk.console.input` (`quit` = Escape, `screenshot` = s/S, arrows, etc.).
Save screenshots in application code; `fbk.widget.toast` can confirm the path.

## Generic: periodic refresh with status widget

```python
import math
import time
from datetime import datetime

import fbk.widget.countdown_spinner as status

REFRESH_INTERVAL_SECONDS = 30.0
KEEPALIVE_SECONDS = 5.0

def redraw(device, base_image, last_updated, remaining_until_refresh):
    if remaining_until_refresh <= status.REFRESH_COUNTDOWN_LEAD_SECONDS:
        image = status.compose_refresh_status(
            base_image,
            last_updated,
            spinner_mode="countdown",
            countdown_seconds=max(1, math.ceil(remaining_until_refresh)))
    else:
        image = status.compose_refresh_status(base_image, last_updated)
    device.write_image(image)

# During a slow fetch, use spinner_mode="loading" and increment spinner_frame each draw.
```

## Generic: stderr-safe refresh logging

```python
import sys
import fbk.console.stderr

if not fbk.console.stderr.stderr_is_interactive_tty():
    sys.stderr.write("refresh ok\n")
    sys.stderr.flush()
```

On fbcon, stderr on the same VT as `/dev/fb0` can repaint text over the framebuffer.
Redirect logs (`2>file`) or gate them as above.

## Reference pattern: photoframebuffer / single-image slideshow

Stack for one photo full-screen (see also `lfb_image_show`):

```python
import framebuffer.fb
import framebuffer.linux_backend
import fbk.image.helper

backend = framebuffer.linux_backend.LinuxFramebufferBackend("/dev/fb0")
device = framebuffer.fb.Framebuffer(backend)
fbk.image.helper.display_image(
    device,
    "/path/to/photo.jpg",
    slideshow_gutter=True)
device.close()
```

`slideshow_gutter=True` adds EXIF-aware footer labels via `fbk.image.gutter`.

## Reference pattern: gooc-style calendar kiosk

[gooc](https://github.com/dsoprea/gooc) (this repo’s parent app) composes:

1. Prefetch on **stderr** before opening fb0 when stderr is not the console TTY.
2. `fbk.console.session.console_show_session` for the show lifetime.
3. App-specific week PIL from `gooc.render.week_view` (not in fbkit).
4. Show loop: 30s refresh, ~5s keepalive redraw, last 10s countdown
   (`REFRESH_COUNTDOWN_LEAD_SECONDS`), toast on screenshot via `fbk.widget.toast`.
5. `GOOC_REFRESH_STDERR=1` (gooc-only) forces refresh logs on a TTY for debugging.

See `src/gooc/entrypoint/gooc.py` (`_run_show_display_loop`, `run_show`).