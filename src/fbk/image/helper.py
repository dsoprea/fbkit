"""Orchestration helpers for showing an image on a framebuffer device."""

import PIL.Image

import framebuffer.fb
from fbk.image import exif, gutter
from fbk.image.image import fit_image


def display_image(
    fb: framebuffer.fb.Framebuffer,
    path: str,
    slideshow_gutter: bool = False,
) -> None:
    """Load an image file, prepare pixels, and write them to the framebuffer.

    Does not change console VT state. On fbcon (same VT as /dev/fb0), wrap the
    session with fbk.console.session.console_show_session and redraw periodically
    via fbk.console.keepalive.wait_with_keepalive.
    """

    img = PIL.Image.open(path)

    # Apply EXIF orientation before scaling so photos display upright.
    img = exif._apply_exif_orientation(img)

    gutter_height = 0
    timestamp_gutter: str | None = None
    model_gutter: str | None = None
    if slideshow_gutter:

        timestamp_gutter, model_gutter = \
            gutter.resolve_gutter_timestamp_model(path, img)
        gutter_height = gutter.compute_slideshow_gutter_height(fb.height)

    content_height = max(1, fb.height - gutter_height)

    # Scale and centre the image within the drawable area above any gutter.
    img = fit_image(img, fb.width, content_height)

    if slideshow_gutter:
        gutter_top_y = content_height
        img = gutter.apply_slideshow_gutter(
            img,
            fb.width,
            fb.height,
            gutter_top_y,
            path,
            timestamp_gutter,
            model_gutter,
        )

    # Write the prepared full-screen image to the device.
    fb.write_image(img)