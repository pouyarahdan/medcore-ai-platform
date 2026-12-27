import io
from PIL import Image
from backend.routers import upload as upload_module
import pytest


@pytest.fixture(autouse=True)
def isolate_upload_directory(tmp_path, monkeypatch):
    monkeypatch.setattr(
        upload_module,
        "UPLOAD_FOLDER",
        str(tmp_path)
    )


def test_upload_image(client):
    # Create a real PNG image in memory
    file = io.BytesIO()

    image = Image.new("RGB", (10, 10), color="white")
    image.save(file, format="PNG")
    file.seek(0)

    response = client.post(
        "/upload-image/",
        files={"file": ("test.png", file, "image/png")}
    )

    assert response.status_code == 200
    assert response.json()["filename"] == "test.png"
    assert response.json()["message"] == "Image uploaded successfully"


def test_upload_invalid_file_type(client):
    file_content = b"this is not an image"
    file = io.BytesIO(file_content)

    response = client.post(
        "/upload-image/",
        files={"file": ("test.txt", file, "text/plain")}
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Unsupported file type"
    }


def test_upload_empty_file(client):
    file = io.BytesIO(b"")

    response = client.post(
        "/upload-image/",
        files={"file": ("empty.png", file, "image/png")}
    )

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Empty file"
    }


def test_upload_file_too_large(client):
    file_content = b"x" * (5 * 1024 * 1024 + 1)
    file = io.BytesIO(file_content)

    response = client.post(
        "/upload-image/",
        files={"file": ("large.png", file, "image/png")}
    )

    assert response.status_code == 413
    assert response.json() == {
        "detail": "File too large. Maximum allowed size is 5 MB."
    }


def test_upload_rejects_fake_png(client):
    fake_image = io.BytesIO(b"This is not a real PNG image")

    response = client.post(
        "/upload-image/",
        files={
            "file": (
                "fake.png",
                fake_image,
                "image/png"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Invalid or corrupted image file"
    )


def test_upload_generates_unique_filenames(client, tmp_path, monkeypatch):
    # Use a temporary directory for test uploads
    monkeypatch.setattr(
        upload_module,
        "UPLOAD_FOLDER",
        str(tmp_path)
    )

    # Upload two different images with the same filename
    for color in ["red", "blue"]:
        file = io.BytesIO()
        image = Image.new("RGB", (10, 10), color=color)
        image.save(file, format="PNG")
        file.seek(0)

        response = client.post(
            "/upload-image/",
            files={"file": ("same.png", file, "image/png")}
        )

        assert response.status_code == 200

    # Both images should exist under different safe names
    saved_files = list(tmp_path.iterdir())

    assert len(saved_files) == 2
    assert saved_files[0].name != saved_files[1].name
    assert all(f.suffix == ".png" for f in saved_files)
    assert all(f.name != "same.png" for f in saved_files)

    # Verify that the stored images are different
    assert saved_files[0].read_bytes() != saved_files[1].read_bytes()


def test_upload_rejects_large_dimensions(client):
    # Create an image larger than 16 million pixels
    file = io.BytesIO()

    image = Image.new(
        "1",
        (4001, 4000),
        color=1
    )

    image.save(file, format="PNG")
    file.seek(0)

    response = client.post(
        "/upload-image/",
        files={
            "file": (
                "large_dimensions.png",
                file,
                "image/png"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"] == (
        "Image dimensions exceed the allowed limit."
    )


def test_upload_rejects_mismatched_image_format(client):
    file = io.BytesIO()

    image = Image.new("RGB", (10, 10), color="white")
    image.save(file, format="JPEG")
    file.seek(0)

    response = client.post(
        "/upload-image/",
        files={
            "file": (
                "fake.png",
                file,
                "image/png"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["detail"] == (
        "Image format does not match content type"
    )
