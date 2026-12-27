
import io

from fastapi import HTTPException
from PIL import Image, UnidentifiedImageError


MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 16_000_000

EXPECTED_FORMATS = {
    "image/jpeg": "JPEG",
    "image/png": "PNG"
}


def validate_image_content(
    file_content: bytes,
    content_type: str | None
) -> str:

    if content_type not in EXPECTED_FORMATS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file type"
        )

    if len(file_content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File too large. Maximum allowed size is 5 MB."
        )

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="Empty file"
        )

    try:
        with Image.open(io.BytesIO(file_content)) as image:
            detected_format = image.format

            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise HTTPException(
                    status_code=413,
                    detail="Image dimensions exceed the allowed limit."
                )

            image.verify()

        # Decode image data to catch additional corruption
        with Image.open(io.BytesIO(file_content)) as image:
            image.load()

    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        Image.DecompressionBombError
    ) as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid or corrupted image file"
        ) from exc

    if detected_format != EXPECTED_FORMATS[content_type]:
        raise HTTPException(
            status_code=400,
            detail="Image format does not match content type"
        )

    return detected_format
