
import os
from uuid import uuid4

from fastapi import APIRouter, File, UploadFile
from fastapi.responses import JSONResponse

from backend.image_validation import (
    MAX_FILE_SIZE,
    validate_image_content
)


router = APIRouter(
    tags=["Uploads"]
)

UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@router.post("/upload-image/")
async def upload_image(file: UploadFile = File(...)):

    # Read the uploaded file with a size limit
    file_content = await file.read(MAX_FILE_SIZE + 1)

    # Validate actual image content
    detected_format = validate_image_content(
        file_content,
        file.content_type
    )

    # Generate a unique and safe filename
    extension = "jpg" if detected_format == "JPEG" else "png"

    unique_filename = f"{uuid4().hex}.{extension}"

    file_location = os.path.join(
        UPLOAD_FOLDER,
        unique_filename
    )

    # Save the validated image
    with open(file_location, "wb") as f:
        f.write(file_content)

    return JSONResponse(
        content={
            "filename": file.filename,
            "message": "Image uploaded successfully"
        }
    )
