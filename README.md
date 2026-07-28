# DocOCR

**A fully offline, self-hosted OCR API for extracting text from PDFs, images, DOCX, and TXT files — no API keys, no internet at runtime.**

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![OCR](https://img.shields.io/badge/OCR-Surya%20(Offline)-8A2BE2?style=for-the-badge)
![License](https://img.shields.io/badge/License-Not%20Specified-lightgrey?style=for-the-badge)

---

## Overview

**DocOCR** is a self-hosted document OCR service built with FastAPI and [Surya OCR](https://github.com/VikParuchuri/surya), designed to run **completely offline** — no external API keys, no cloud calls, and no usage quotas at request time.

It was built to solve a common problem with cloud-based OCR APIs: dependency on third-party services, recurring costs, rate limits, and data-privacy concerns when processing potentially sensitive documents. DocOCR bakes the OCR models directly into the Docker image at build time, so once deployed, the container never needs internet access again.

The engine supports **automatic Arabic, English, and mixed Arabic/English text recognition** with no language flag required, making it especially useful for bilingual document workflows.

**Main use cases:**
- Digitizing scanned PDFs and images into searchable, clean text
- Extracting text from `.docx` and `.txt` files through a single unified API
- Self-hosted OCR for privacy-sensitive documents (contracts, CVs, forms, archives)
- Batch/automated document processing pipelines that need a local OCR endpoint

---

## Features

- 🔌 **Fully Offline OCR Engine** — powered by Surya OCR, models baked into the Docker image at build time (`HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`)
- 🌍 **Automatic Arabic / English / Mixed Language Detection** — no language parameter needed
- 📄 **PDF OCR** — renders and OCRs pages one at a time (via PyMuPDF) to keep memory flat on large, multi-page documents
- 🖼️ **Image OCR** — any standard image format supported by Pillow
- 📝 **DOCX Text Extraction** — via `python-docx`
- 📃 **TXT Passthrough & Cleaning** — reads and normalizes plain text files
- 🧹 **Text Cleaning Pipeline** — normalizes line endings, collapses blank lines and extra whitespace
- 📤 **PDF Export** — generates a downloadable PDF of extracted text with proper Arabic shaping/bidi rendering (`arabic-reshaper`, `python-bidi`, ReportLab)
- 📤 **TXT Export** — generates a downloadable `.txt` of extracted text
- ⚡ **FastAPI Backend** — single `/ocr` endpoint handles all supported file types
- 🐳 **Docker Ready** — one command to build and run, models pre-cached in the image
- 🖥️ **Web Interface** — served via Jinja2 templates and a static file mount
- 📊 **Structured Logging** — every request logged to file and console (`logs/ocr.log`)
- 🧯 **Per-Page Failure Isolation** — a failed PDF page is marked `[OCR FAILED]` instead of aborting the whole document

---

## Architecture

```mermaid
flowchart TD
    A[User] --> B[Web Interface index.html]
    B --> C[FastAPI /ocr endpoint]
    C --> D{File Type?}
    D -->|PDF| E[pdf_service: render pages one at a time]
    D -->|Image| F[ocr_service: Surya OCR]
    D -->|DOCX| G[docx_service: python-docx]
    D -->|TXT| H[txt_service: read + decode]
    E --> F
    F --> I[text_cleaner: normalize & clean text]
    G --> I
    H --> I
    I --> J[pdf_export: build downloadable PDF]
    I --> K[txt_export: build downloadable TXT]
    J --> L[JSON Response: text + download links]
    K --> L
    L --> A
```

---

## Screenshots

> Screenshots are not included in this repository. Add your own captures below.

**Home Page**
`![Home Page](docs/screenshots/home.png)`

**OCR Results**
`![OCR Results](docs/screenshots/results.png)`

**Downloads**
`![Downloads](docs/screenshots/downloads.png)`

---

## Tech Stack

| Layer                | Technology                                                        |
|-----------------------|--------------------------------------------------------------------|
| Language              | Python 3.11                                                        |
| Backend Framework     | FastAPI + Uvicorn                                                   |
| Frontend              | Jinja2-rendered HTML template + static assets                      |
| OCR Engine            | Surya OCR (`surya-ocr==0.13.1`, offline detection + recognition)   |
| PDF Processing        | PyMuPDF (`fitz`) for page rendering & counting                     |
| PDF Export            | ReportLab + `arabic-reshaper` + `python-bidi`                      |
| DOCX Parsing          | `python-docx`                                                      |
| Image Handling        | Pillow                                                              |
| Logging               | Python `logging` (file + console handlers)                         |
| Containerization      | Docker (`python:3.11-slim` base image)                             |

---

## Project Structure

```
doc-ocr/
├── app.py                 # FastAPI application & /ocr endpoint
├── ocr_service.py         # Offline Surya OCR wrapper (detection + recognition)
├── pdf_service.py         # PDF page counting & page-by-page rendering (PyMuPDF)
├── docx_service.py        # DOCX -> plain text extraction
├── txt_service.py         # TXT file reading
├── text_cleaner.py        # Text normalization / cleanup
├── pdf_export.py          # Extracted text -> downloadable PDF (with Arabic support)
├── txt_export.py          # Extracted text -> downloadable TXT
├── logger_config.py        # File + console logger setup
├── test_ocr.py             # Smoke test for the OCR engine
├── test_pdf.py             # Smoke test for PDF -> image conversion
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env                    # No secrets required; kept for compose compatibility
├── templates/               # Jinja2 templates (index.html) — served at "/"
├── static/                  # Static frontend assets — served at "/static"
├── uploads/                 # Temporary storage for incoming files (auto-created)
│   └── pages/                # Temporary per-page PDF renders (auto-created)
└── downloads/                # Generated PDF/TXT exports served at "/downloads" (auto-created)
```

---

## Installation

### Option 1 — Docker (Recommended)

```bash
git clone https://github.com/<your-username>/doc-ocr.git
cd doc-ocr
docker compose up --build
```

The first build downloads the Surya OCR model weights from Hugging Face and bakes them into the image — this requires internet access **only during the build**. Once built, the container runs fully offline.

The app will be available at **http://localhost:8000**.

### Option 2 — Local (without Docker)

```bash
git clone https://github.com/<your-username>/doc-ocr.git
cd doc-ocr

python -m venv venv
source venv/bin/activate    # Windows: venv\Scripts\activate

pip install -r requirements.txt

# Pre-download and cache the OCR models (one-time, requires internet)
python -c "from ocr_service import warmup; warmup()"

uvicorn app:app --host 0.0.0.0 --port 8000
```

> **Note:** Running locally requires system libraries used by PyMuPDF/Pillow rendering (e.g. `poppler-utils`, `libgl1`, `libglib2.0-0`) — see the `Dockerfile` for the exact packages installed on Debian-based systems.

---

## Usage

1. Open **http://localhost:8000** in your browser to load the web interface.
2. Upload a **PDF, image, DOCX, or TXT** file.
3. The server extracts and cleans the text, page by page for PDFs.
4. The response includes the extracted text directly, plus links to download it as a **PDF** or **TXT** file from `/downloads`.

---

## API Documentation

### `GET /`
Serves the web interface (`templates/index.html`).

---

### `GET /health`
Basic health check.

**Response**
```json
{
  "status": "healthy"
}
```

---

### `POST /ocr`
Runs OCR / text extraction on an uploaded file and returns the extracted text plus download links.

**Request**
- Content-Type: `multipart/form-data`
- Field: `file` — a PDF, image, DOCX, or TXT file

```bash
curl -X POST "http://localhost:8000/ocr" \
  -F "file=@document.pdf"
```

**Response**
```json
{
  "success": true,
  "filename": "document.pdf",
  "content_type": "application/pdf",
  "pages": 3,
  "processed_pages": 3,
  "failed_pages": 0,
  "execution_time": 4.87,
  "downloads": {
    "pdf": "/downloads/document.pdf",
    "txt": "/downloads/document.txt"
  },
  "text": "\n\n========== PAGE 1 ==========\n\n...extracted text..."
}
```

**Error Response** (`500`)
```json
{
  "detail": "<error message>"
}
```

---

### `GET /downloads/{filename}`
Static file mount serving generated PDF/TXT exports.

---

## Supported File Types

| Type   | Detection Method                                  | Extraction Method            |
|--------|-----------------------------------------------------|-------------------------------|
| PDF    | `content_type == application/pdf` or `.pdf` extension | Rendered page-by-page → OCR (Surya) |
| Image  | Fallback (any file not matched above)                | Direct OCR (Surya)             |
| DOCX   | `content_type` or `.docx` extension                  | `python-docx` paragraph extraction |
| TXT    | `content_type == text/plain` or `.txt` extension      | Direct read (UTF-8, errors ignored) |

---

## Performance

- **PDF pages are processed sequentially, one at a time.** Each page is rendered to a PNG at 300 DPI, OCR'd, then deleted from disk before the next page is rendered — this keeps memory and disk usage flat regardless of document size (tested design intent for 100/200/300+ page PDFs), at the cost of per-page (rather than parallel) processing time.
- **Model loading happens once at application startup** (`warmup()` in the `startup` event), so the first incoming request does not pay the model-load cost.
- **A failed page does not abort the request** — it is marked `[OCR FAILED]` in the output and counted in `failed_pages`, while the rest of the document continues processing.
- No formal throughput/accuracy benchmarks are included in this repository; actual performance depends on hardware (CPU-only by default, `TORCH_DEVICE=cpu`), document size, and page complexity.

---

## Configuration

DocOCR requires **no API keys or secrets**. The `.env` file is kept only because `docker-compose.yml` references it via `env_file: .env` — it can remain empty.

| Variable               | Set In      | Purpose                                                   |
|-------------------------|-------------|-------------------------------------------------------------|
| `HF_HUB_OFFLINE`        | Dockerfile   | Forces Hugging Face Hub to never make network calls at runtime |
| `TRANSFORMERS_OFFLINE`  | Dockerfile   | Forces the `transformers` library into fully offline mode      |
| `TORCH_DEVICE`          | Dockerfile   | Sets inference device (`cpu` by default)                       |

---

## Docker

The included `Dockerfile`:
- Uses `python:3.11-slim` as the base image
- Installs system dependencies required for PDF/image rendering (`poppler-utils`, `libgl1`, `libglib2.0-0`, `libsm6`, `libxext6`, `libxrender1`, `libgomp1`)
- Installs Python dependencies from `requirements.txt`
- **Downloads and bakes the Surya OCR models into the image at build time** (`RUN python -c "from ocr_service import warmup; warmup()"`), so the container needs internet access only once, during build
- Forces offline mode at runtime via environment variables
- Exposes port `8000` and starts the app with `uvicorn`

`docker-compose.yml` maps the container's port `8000`, mounts `./uploads` for persistence, and loads `.env`.

```bash
docker compose up --build
```

---

## Roadmap

> The following are potential future improvements and are **not currently implemented**.

- [ ] GPU-accelerated inference (`TORCH_DEVICE=cuda`) documentation and support
- [ ] Async/parallel PDF page processing for faster large-document turnaround
- [ ] Authentication / API key layer for multi-tenant deployments
- [ ] Configurable OCR DPI and language hints via API parameters
- [ ] Persistent job queue for very large batch uploads
- [ ] Automated cleanup/expiry policy for the `downloads/` directory
- [ ] CI pipeline with automated tests (`test_ocr.py`, `test_pdf.py` currently run manually)

---

## Contributing

Contributions are welcome!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Commit your changes with clear messages
4. Ensure the app builds and runs via `docker compose up --build`
5. Open a Pull Request describing your changes and motivation

Please keep changes focused and avoid introducing external API dependencies, in line with the project's fully-offline design philosophy.

---

## License

License not specified.

---

## Author

**Developed by Sherif Mohamed**

- GitHub: [your-github-profile](https://github.com/your-github-profile)
- LinkedIn: [your-linkedin-profile](https://www.linkedin.com/in/your-linkedin-profile)
