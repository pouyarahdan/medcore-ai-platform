# MedCore AI Platform

**An early-stage, research-oriented backend for medical image analysis.**

MedCore AI is a personal software engineering and machine learning project exploring how to build a modular platform for medical image workflows. The long-term goal is a plugin-oriented architecture that can support different imaging tasks and AI models.

> **Project status:** Backend foundation and image-input validation are implemented. The current classifier is a **mock** that returns a fixed result; real model inference and the plugin system are **not implemented yet**.
>
> **Medical disclaimer:** This project is for software development, research, and education only. It is **not a medical device** and must **not** be used for diagnosis, treatment decisions, or clinical care. Do not upload real patient images or identifiable health information.

## Current Features

- REST API built with **FastAPI**.
- Health endpoint that checks SQLite database connectivity.
- PNG/JPEG image upload with shared input validation:
  - Maximum upload size of **5 MiB**.
  - Maximum image size of **16 million pixels**.
  - MIME type and actual image format consistency checks.
  - Image integrity and decoding checks using **Pillow**.
  - Random UUID-based filenames for stored uploads.
- Analysis endpoint that validates the input and records a **placeholder** result.
- SQLite persistence through **SQLAlchemy**.
- Endpoints for listing analysis results and fetching a result by job ID.
- Automated tests using **pytest** and FastAPI's test client.

### Current Limitations

- **No trained medical imaging model is connected.** The current `SimpleClassifier` returns `Normal` with a fixed confidence value of `0.85`. This output has **no clinical meaning**.
- The plugin manager and model plugin interface are planned architecture, not working features.
- A production-ready frontend and Docker deployment are not included in the working MVP yet.
- There is currently no authentication or authorization for analysis results. The API is intended for **local development**, not public deployment.
- The upload endpoint currently returns the original filename, while the server stores the file under a UUID filename. A file-reference API is planned.

## Tech Stack

| Layer | Technology |
| --- | --- |
| API | Python, FastAPI, Uvicorn |
| Persistence | SQLAlchemy, SQLite |
| Image validation | Pillow |
| Testing | pytest, HTTPX / FastAPI TestClient |
| Planned ML integration | PyTorch, medical image classification models |

## How It Works Today

```text
                    FastAPI application
                            |
             +--------------+---------------+
             |              |               |
       /upload-image/     /analyze      /results/*
             |              |               |
             +------+-------+               |
                    |                       |
            Shared image validation          |
                    |                       |
              +-----+-----+                 |
              |           |                 |
       Save UUID file  Mock classifier       |
                          |                  |
                    SQLAlchemy + SQLite -----+
```

Both image endpoints use the same validation module in `backend/image_validation.py`.


### Architecture Documentation

For a detailed overview of the backend architecture,
component responsibilities, and API workflows, see:

[View Architecture Documentation](docs/ARCHITECTURE.md)


## Getting Started

Run these commands **from the repository root**.

### Requirements

- Python 3.13 (the version currently used for local development).
- Git (to clone the repository).

### 1. Clone the repository

```bash
git clone https://github.com/pouyarahdan/medcore-ai-platform.git
cd medcore-ai-platform
```

### 2. Create and activate a virtual environment

**Windows (Command Prompt):**

```cmd
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

For running the backend:

```bash
python -m pip install -r requirements.txt
```

For development and tests:

```bash
python -m pip install -r requirements-dev.txt
```

### 4. Start the API

```bash
python -m uvicorn backend.main:app --reload
```

Open:

- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

The app creates its SQLite database tables when the backend starts. Uploaded images are written to the local `uploads/` directory, which is excluded from Git.

## API Endpoints

| Method | Endpoint | Current behavior |
| --- | --- | --- |
| `GET` | `/` | Basic backend status message |
| `GET` | `/health` | Database connectivity check |
| `POST` | `/upload-image/` | Validate and save a PNG/JPEG file |
| `POST` | `/analyze` | Validate an image, run the mock classifier, and create an analysis job record |
| `GET` | `/results` | List stored analysis results |
| `GET` | `/results/{job_id}` | Retrieve a stored result by job ID; returns 404 if absent |

For `/upload-image/` and `/analyze`, send the image as a multipart form field named **`file`**.

An example response from `POST /analyze`:

```json
{
  "job_id": "<generated-uuid>",
  "status": "completed"
}
```

The corresponding record can be retrieved through `GET /results/{job_id}`. Its prediction and confidence are currently placeholder values.

### Image input rules

- Accepted formats: JPEG and PNG.
- Maximum encoded file size: 5 MiB.
- Maximum pixel count: 16,000,000.
- Unsupported, empty, corrupted, or format-mismatched inputs are rejected.

## Running Tests

```bash
python -m pytest -q
python -m pip check
```

At the time of this documentation update, **21 automated tests passed locally**. This is a baseline for regression testing, not a security audit or proof of clinical validity.

## Project Structure

```text
medcore-ai-platform/
├── backend/
│   ├── ai/                 # Current mock classifier and ML-related code
│   ├── core/               # Application settings
│   ├── database/           # SQLite and SQLAlchemy models/session
│   ├── routers/            # Upload, analyze, and results API routes
│   ├── schemas/            # Response data models
│   ├── services/           # Analysis workflow
│   ├── tests/              # Automated backend tests
│   ├── image_validation.py # Shared image validation
│   ├── main.py             # FastAPI app entry point
│   └── storage.py          # Database result operations
├── uploads/                # Runtime uploads, ignored by Git
├── requirements.txt
└── requirements-dev.txt
```

Other directories in the repository are exploratory or reserved for future development; their presence does not indicate a completed feature.

## Roadmap

- [x] Establish the FastAPI backend and SQLite persistence.
- [x] Add upload and analysis routes with shared image validation.
- [x] Introduce automated backend tests.
- [ ] Improve upload metadata, storage lifecycle, API authentication, and deployment configuration.
- [ ] Integrate a real image-classification model and document its evaluation methodology and limitations.
- [ ] Demonstrate an end-to-end inference workflow.
- [ ] Deliver a usable MVP with reproducible setup and tests.
- [ ] Design and implement an actual plugin system.
- [ ] Explore segmentation, other imaging modalities, and optional LLM-assisted research workflows.

## Scope and Responsible Use

MedCore AI is a learning and engineering portfolio project. The roadmap describes planned work rather than released capabilities. Model quality, generalization, privacy, security, and clinical suitability would require separate validation before any real-world medical application.
