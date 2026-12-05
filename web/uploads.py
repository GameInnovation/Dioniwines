"""Validation shared by public forms and Django Admin image fields."""

from pathlib import Path

from django.core.exceptions import ValidationError
from PIL import Image, UnidentifiedImageError

IMAGE_TYPES = {
    ".jpg": ("JPEG", "image/jpeg"),
    ".jpeg": ("JPEG", "image/jpeg"),
    ".png": ("PNG", "image/png"),
    ".webp": ("WEBP", "image/webp"),
}


def validate_image_upload(file):
    if getattr(file, "_committed", False):
        return
    if file.size > 5 * 1024 * 1024:
        raise ValidationError("Choose an image no larger than 5 MB.")
    allowed = IMAGE_TYPES.get(Path(file.name).suffix.lower())
    if not allowed:
        raise ValidationError("Choose a JPEG, PNG, or WebP image.")
    try:
        file.seek(0)
        with Image.open(file) as image:
            if image.format != allowed[0]:
                raise ValidationError("The file extension must match the image format.")
            if image.width * image.height > 25_000_000:
                raise ValidationError("Choose an image with at most 25 megapixels.")
            image.verify()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError, UnidentifiedImageError) as error:
        raise ValidationError("Choose a valid image.") from error
    finally:
        file.seek(0)
