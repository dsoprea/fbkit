# loadframebuffer

Load images from disk, apply EXIF orientation and letterboxing, optional slideshow footer gutter, and write to a [linux-framebuffer](https://github.com/dsoprea/photoframebuffer) `Framebuffer`.

## Install

From the photoframebuffer repo, use `./script/install.sh`, or:

```
pip install -e vendor/framebuffer
pip install -e vendor/image
```

`linux-framebuffer` must be installed before `loadframebuffer` (imported as `framebuffer`).

## Usage

After install, display one image on a framebuffer and exit when any key is pressed:

```
lfb_image_show /dev/fb0 /path/to/photo.jpg
```

Library use:

```
import framebuffer.fb
import lfb.helper

backend = ...  # platform backend (e.g. framebuffer.linux_backend or framebuffer.adapter)
fb = framebuffer.fb.Framebuffer(backend)
lfb.helper.display_image(fb, "/path/to/photo.jpg", slideshow_gutter=True)
```

| Module | Role |
|---|---|
| `lfb.exif` | EXIF orientation and capture metadata |
| `lfb.image` | Fit-to-viewport scaling and letterboxing |
| `lfb.gutter` | Slideshow footer overlay |
| `lfb.helper` | `display_image` orchestration |

## Tests

```
python -m unittest discover -v tests/
```