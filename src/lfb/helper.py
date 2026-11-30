"""Orchestration helpers for showing an image on a framebuffer device."""

import PIL.Image

import framebuffer.fb
import lfb.exif
import lfb.gutter
import lfb.image


def display_image(
    fb: framebuffer.fb.Framebuffer,
    path: str,
    slideshow_gutter: bool = False,
) -> None:
    """Load an image file, prepare pixels, and write them to the framebuffer."""

    img = PIL.Image.open(path)

    # Apply EXIF orientation before scaling so photos display upright.
    img = lfb.exif._apply_exif_orientation(img)

    gutter_height = 0
    timestamp_gutter: str | None = None
    model_gutter: str | None = None
    if slideshow_gutter:

        timestamp_gutter, model_gutter = \
            lfb.gutter.resolve_gutter_timestamp_model(path, img)
        gutter_height = lfb.gutter.compute_slideshow_gutter_height(fb.height)

    content_height = max(1, fb.height - gutter_height)

    # Scale and centre the image within the drawable area above any gutter.
    img = lfb.image.fit_image(img, fb.width, content_height)

    if slideshow_gutter:
        gutter_top_y = content_height
        img = lfb.gutter.apply_slideshow_gutter(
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