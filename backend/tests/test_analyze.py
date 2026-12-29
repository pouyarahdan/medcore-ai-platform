
import io
from PIL import Image


def create_test_png():
    file = io.BytesIO()

    image = Image.new("RGB", (10, 10), color="white")
    image.save(file, format="PNG")

    return file.getvalue()


def test_analyze_with_file(client, mock_classifier):
    file_content = create_test_png()

    response = client.post(
        "/analyze",
        files={
            "file": (
                "test.png",
                file_content,
                "image/png"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "job_id" in data
    assert data["status"] == "completed"


def test_analyze_result_can_be_retrieved(
    client, mock_classifier
):
    file_content = create_test_png()

    response = client.post(
        "/analyze",
        files={
            "file": (
                "integration_test.png",
                file_content,
                "image/png"
            )
        }
    )

    assert response.status_code == 200

    analyze_data = response.json()
    job_id = analyze_data["job_id"]

    result_response = client.get(f"/results/{job_id}")

    assert result_response.status_code == 200

    result_data = result_response.json()

    assert result_data["job_id"] == job_id
    assert result_data["filename"] == "integration_test.png"
    assert result_data["prediction"] == "Normal"
    assert result_data["confidence"] == 0.85
    assert result_data["status"] == "completed"


def test_analyze_invalid_file_type(client):
    response = client.post(
        "/analyze",
        files={
            "file": (
                "test.txt",
                b"this is not an image",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Unsupported file type"
    }


def test_analyze_empty_file(client):
    response = client.post(
        "/analyze",
        files={
            "file": (
                "empty.png",
                b"",
                "image/png"
            )
        }
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Empty file"
    }


def test_analyze_rejects_fake_image(client):
    response = client.post(
        "/analyze",
        files={
            "file": (
                "fake.png",
                b"This is not a real image",
                "image/png"
            )
        }
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Invalid or corrupted image file"
    }


def test_analyze_rejects_oversized_file(client):
    file_content = b"x" * (5 * 1024 * 1024 + 1)

    response = client.post(
        "/analyze",
        files={
            "file": (
                "large.png",
                file_content,
                "image/png"
            )
        }
    )

    assert response.status_code == 413
    assert response.json() == {
        "detail": "File too large. Maximum allowed size is 5 MB."
    }
