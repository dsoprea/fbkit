"""EXIF orientation and metadata extraction for framebuffer display."""

import PIL.Image

# EXIF tag IDs used for orientation and metadata.
_EXIF_TAG_DATETIME_ORIGINAL = 36867  # DateTimeOriginal (preferred)
_EXIF_TAG_DATETIME = 306             # DateTime (fallback)
_EXIF_TAG_MODEL = 272                # Model
_EXIF_TAG_ORIENTATION = 274          # Orientation

# EXIF orientation values that require a transpose instead of a plain rotation.
_EXIF_TRANSPOSE_BY_ORIENTATION = {
    2: PIL.Image.Transpose.FLIP_LEFT_RIGHT,
    3: PIL.Image.Transpose.ROTATE_180,
    4: PIL.Image.Transpose.FLIP_TOP_BOTTOM,
    5: PIL.Image.Transpose.TRANSPOSE,
    6: PIL.Image.Transpose.ROTATE_270,
    7: PIL.Image.Transpose.TRANSVERSE,
    8: PIL.Image.Transpose.ROTATE_90,
}


def _read_exif_orientation_tag(img: PIL.Image.Image) -> int:
    """Return the EXIF Orientation tag as an integer in 1..8, or 1 when absent."""

    try:
        exif = img.getexif()
    except Exception:
        return 1

    if not exif:
        return 1

    if _EXIF_TAG_ORIENTATION not in exif:
        return 1

    raw_value = exif[_EXIF_TAG_ORIENTATION]
    try:
        orientation = int(raw_value)
    except (TypeError, ValueError):
        return 1

    if orientation < 1 or orientation > 8:
        return 1

    return orientation


def _transpose_for_exif_orientation(img: PIL.Image.Image, orientation: int) -> PIL.Image.Image:
    """Apply the transpose implied by a normalized EXIF orientation tag."""

    if orientation == 1:
        return img

    method = _EXIF_TRANSPOSE_BY_ORIENTATION[orientation]

    return img.transpose(method)


def _apply_exif_orientation(img: PIL.Image.Image) -> PIL.Image.Image:
    """Rotate or mirror pixel data according to the EXIF Orientation tag."""

    orientation = _read_exif_orientation_tag(img)

    return _transpose_for_exif_orientation(img, orientation)


def _extract_exif_timestamp_model(img: PIL.Image.Image) -> tuple[str | None, str | None]:
    # Read timestamp and model independently for the slideshow gutter strip.
    try:
        exif = img.getexif()
    except Exception:
        return None, None

    if not exif:
        return None, None

    # Prefer DateTimeOriginal; fall back to DateTime if absent.
    timestamp = exif.get(_EXIF_TAG_DATETIME_ORIGINAL) or exif.get(_EXIF_TAG_DATETIME)
    model = exif.get(_EXIF_TAG_MODEL)

    # Strip surrounding whitespace that some cameras embed in string fields.
    if timestamp:
        timestamp = str(timestamp).strip()
    if model:
        model = str(model).strip()

    return timestamp or None, model or None