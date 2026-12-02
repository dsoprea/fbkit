# loadframebuffer (fbkit)

Load images from disk, apply EXIF orientation and letterboxing, optional slideshow footer gutter,
and write to a [linux-framebuffer](https://github.com/dsoprea/framebuffer) `Framebuffer`.

Console keyboard input, VT session setup, PIL fonts, and kiosk overlays (countdown, spinner, toast)
live in the same package under `fbk.console`, `fbk.style`, and `fbk.widget`.

## Install

From a repo that vendors both packages (e.g. gooc):

```
pip install -e vendor/framebuffer
pip install -e vendor/fbkit
```

`linux-framebuffer` must be installed before `loadframebuffer` (imported as `framebuffer`).

## Quick start

Display one image and exit when any key is pressed:

```
lfb_image_show /dev/fb0 /path/to/photo.jpg
```

Library use:

```python
import fbk.framebuffer.kiosk
import fbk.image.helper

with fbk.framebuffer.kiosk.framebuffer_kiosk("/dev/fb0") as device:
    fbk.image.helper.display_image(device, "/path/to/photo.jpg", slideshow_gutter=True)
```

For kiosk loops, status overlays, and fbcon-safe logging, see **[EXAMPLES.md](EXAMPLES.md)** and **[TRICKY_BUGS.md](TRICKY_BUGS.md)**.

## Modules

| Module | Role |
|---|---|
| `fbk.image.exif` | EXIF orientation and capture metadata |
| `fbk.image.image` | Fit-to-viewport scaling and letterboxing (`fit_image`) |
| `fbk.image.gutter` | Slideshow footer overlay |
| `fbk.image.helper` | `display_image` orchestration |
| `fbk.console.input` | Cbreak keyboard session and key polling |
| `fbk.console.session` | VT cursor, blanking, `console_show_session` |
| `fbk.console.stderr` | Console TTY detection, `write_line_safe` |
| `fbk.console.keepalive` | `wait_with_keepalive` redraw loop |
| `fbk.framebuffer.kiosk` | `framebuffer_kiosk` device + VT session |
| `fbk.style.fonts` | PIL UI fonts (DejaVu paths + default fallback) |
| `fbk.widget.countdown_spinner` | Clock / loading spinner / pre-refresh countdown overlay |
| `fbk.widget.toast` | Bottom confirmation bar |

## Tests

```
python -m unittest discover -v tests/
python -m pytest tests/console tests/style tests/widget -p no:pytest_cov -q
```