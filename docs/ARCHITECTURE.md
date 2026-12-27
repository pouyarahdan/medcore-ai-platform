
# MedCore AI Platform | Architecture

## 1. Overview

MedCore AI is an early-stage medical image analysis
platform built with Python and FastAPI.

The current implementation provides REST APIs for
image uploading, validation, analysis, and result
retrieval.

The long-term goal is a modular, plugin-oriented
medical AI platform.

## 2. Current Architecture


```mermaid
flowchart TD
    Client["API Client"] --> API["FastAPI Backend"]

    API --> Upload["Upload Endpoint"]
    API --> Analyze["Analyze Endpoint"]
    API --> Results["Results Endpoints"]

    Upload --> UV["Image Validation - Upload"]
    UV --> Files["Local File Storage"]

    Analyze --> AV["Image Validation - Analyze"]
    AV --> Service["Analysis Service"]

    Service --> Classifier["Mock Classifier"]
    Service --> Storage["Database Operations"]

    Results --> Storage
    Storage --> DB[("SQLite Database")]
```


## 3. Core Components

### API Layer

- `backend/main.py`: FastAPI application entry point.
- `backend/routers/upload.py`: Image upload endpoint.
- `backend/routers/analyze.py`: Analysis endpoint.
- `backend/routers/results.py`: Result retrieval endpoints.

### Image Validation

`backend/image_validation.py`

Provides shared validation for upload and analysis:

- Maximum file size: 5 MB
- Supported image formats: JPEG and PNG
- Image content verification using Pillow
- Maximum image dimensions: 16 million pixels
- MIME type and detected format consistency

Uploaded images are saved using UUID-based filenames.

### Analysis Service

`backend/services/analyze_service.py`

Coordinates the analysis workflow and stores results.

The current classifier is a placeholder implementation.
It returns a fixed prediction rather than performing
real medical image inference.

### Database

SQLAlchemy is used for database operations.

SQLite currently stores analysis results and job IDs.

## 4. Current API Workflow

### Upload

1. Client submits an image.
2. Backend validates the image.
3. A unique filename is generated.
4. The image is saved to local storage.

### Analyze

1. Client submits an image directly.
2. Backend validates the image.
3. Analysis service invokes the placeholder classifier.
4. The result is saved to SQLite.
5. Backend returns a job ID.

### Results

Clients can retrieve stored analysis results
using the results endpoints.

## 5. Planned Architecture

Future development may include:

- Trained medical image classification models
- Model evaluation and reproducible experiments
- Plugin management and modular model integration
- Web frontend
- Docker-based deployment
- Advanced monitoring and logging

These components are planned and should not be
considered implemented features.

## 6. Medical Disclaimer

MedCore AI is currently an educational and
research-oriented software project.

It is not clinically validated and must not
be used for medical diagnosis or treatment decisions.
