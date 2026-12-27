
from fastapi import APIRouter, File, UploadFile, Depends
from sqlalchemy.orm import Session

from backend.services.analyze_service import run_analysis
from backend.database.database import get_db
from backend.image_validation import (
    MAX_FILE_SIZE,
    validate_image_content
)


router = APIRouter(
    tags=["Analysis"]
)


@router.post("/analyze")
async def analyze(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Read the uploaded file with a size limit
    file_content = await file.read(MAX_FILE_SIZE + 1)

    # Validate the image using shared security rules
    validate_image_content(
        file_content,
        file.content_type
    )

    # Reset the file pointer before analysis
    await file.seek(0)

    # Run the analysis service
    return await run_analysis(file, db)
