# fbkit examples

`loadframebuffer` (`fbk`) bundles image display, console TTY helpers, fonts, and PIL overlays.
Install `linux-framebuffer` first, then `loadframebuffer`. See [README.md](README.md) and [TRICKY_BUGS.md](TRICKY_BUGS.md).

## Kiosk checklist (fbcon on the same VT as `/dev/fb0`)

1. Use `fbk.framebuffer.kiosk.framebuffer_kiosk` or `console_show_session` for the process lifetime.
2. Do not write to stdout/stderr on an interactive console TTY; use `write_line_safe` or redirect (`2>file`).
3. While idle, call `wait_with_keepalive` so the image is redrawn every few seconds.
4. Call `Framebuffer.sync_geometry()` before redraw when the session is long-lived (keepalive does this).
5. Call `Framebuffer.close()` when finished (kiosk helper does this).

## Generic: minimal static image on fb0

```python
import fbk.framebuffer.kiosk
import fbk.image.helper

with fbk.framebuffer.kiosk.framebuffer_kiosk("/dev/fb0") as device:
    fbk.image.helper.display_image(device, "/path/to/photo.jpg")
```

## Generic: wait for input with keepalive

```python
import fbk.console.input
import fbk.console.keepalive
import fbk.framebuffer.kiosk

with fbk.framebuffer.kiosk.framebuffer_kiosk("/dev/fb0") as device:
  # device.write_image(...) or display_image(...)

    def redraw():
        device.write_image(build_frame())

    with fbk.console.input.navigation_keyboard_session() as keyboard:
        fbk.console.keepalive.wait_with_keepalive(
            device,
            redraw,
            keyboard.read_key,
            30.0,
        )
```

## Generic: interactive kiosk loop

```python
import fbk.console.input
import fbk.console.keepalive
import fbk.framebuffer.kiosk
import fbk.widget.countdown_spinner
import PIL.Image
from datetime import datetime

def build_frame(device):
    base = PIL.Image.new("RGB", (device.width, device.height), (32, 33, 36))
  # ... draw your content on base ...
    return fbk.widget.countdown_spinner.compose_refresh_status(
        base, datetime.now().astimezone())

with fbk.framebuffer.kiosk.framebuffer_kiosk("/dev/fb0") as device:
    with fbk.console.input.navigation_keyboard_session() as keyboard:
        while True:
            def redraw():
                device.write_image(build_frame(device))

            key_name = fbk.console.keepalive.wait_with_keepalive(
                device,
                redraw,
                keyboard.read_key,
                5.0,
            )
            if key_name == "quit":
                device.clear()
                break
```

Keys come from `fbk.console.input` (`quit` = Escape, `screenshot` = s/S, arrows, etc.).
Save screenshots in application code; `fbk.widget.toast` can confirm the path.

## Generic: periodic refresh with status widget

```python
import math
import fbk.console.keepalive
import fbk.widget.countdown_spinner as status

REFRESH_INTERVAL_SECONDS = 30.0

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

## Generic: fbcon-safe logging

```python
import fbk.console.stderr

fbk.console.stderr.write_line_safe("refresh ok\n")
```

## Reference pattern: photoframebuffer slideshow

```python
import fbk.console.keepalive
import fbk.console.stderr
import fbk.framebuffer.kiosk
import fbk.image.helper

def poll_navigation_key(timeout):
    ...  # app-specific raw or navigation keyboard

with fbk.framebuffer.kiosk.framebuffer_kiosk("/dev/fb0") as device:
    fbk.image.helper.display_image(device, path, slideshow_gutter=True)
    fbk.console.stderr.write_line_safe("displaying: {0}".format(path))
    fbk.console.keepalive.wait_with_keepalive(
        device,
        lambda: fbk.image.helper.display_image(device, path, slideshow_gutter=True),
        poll_navigation_key,
        300.0,
    )
```

## Reference pattern: gooc-style calendar kiosk

[gooc](https://github.com/dsoprea/gooc) composes prefetch logging, `framebuffer_kiosk`, week PIL rendering, and a show loop with keepalive plus refresh overlays. See `src/gooc/entrypoint/gooc.py`.