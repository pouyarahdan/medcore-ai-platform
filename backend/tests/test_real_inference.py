from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image


MODEL_PATH = Path(
    "backend/ai/checkpoints/resnet18_pneumonia.pt"
)


def test_real_model_end_to_end(client):
    if not MODEL_PATH.exists():
        pytest.skip("Trained model checkpoint not available")

    # Create a valid PNG image
    image = Image.new(
        "RGB",
        (300, 200),
        color="white"
    )

    image_bytes = BytesIO()
    image.save(image_bytes, format="PNG")

    # Send the image to the real API
    response = client.post(
        "/analyze",
        files={
            "file": (
                "test_image.png",
                image_bytes.getvalue(),
                "image/png"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "completed"
    assert "job_id" in data

    # Retrieve prediction from the database
    result_response = client.get(
        f"/results/{data['job_id']}"
    )

    assert result_response.status_code == 200

    result = result_response.json()

    assert result["filename"] == "test_image.png"
    assert result["prediction"] in [
        "Normal",
        "Pneumonia"
    ]
    assert 0.0 <= result["confidence"] <= 1.0
    assert result["status"] == "completed"