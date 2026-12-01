"""Load and fit images for framebuffer display."""

import PIL.Image


def fit_image(
    img: PIL.Image.Image,
    viewport_width: int,
    viewport_height: int,
) -> PIL.Image.Image:
    """Scale and centre an image on a black canvas matching the viewport size."""

    # Normalise to RGB so downstream encoding always operates on 3 channels.
    img = img.convert("RGB")

    # Shrink the image to fit within the viewport bounds, preserving aspect ratio.
    img.thumbnail((viewport_width, viewport_height), PIL.Image.LANCZOS)

    # Centre the scaled image on a black canvas that matches the viewport size.
    canvas = PIL.Image.new("RGB", (viewport_width, viewport_height), (0, 0, 0))
    x = (viewport_width - img.width) // 2
    y = (viewport_height - img.height) // 2
    canvas.paste(img, (x, y))

    return canvas