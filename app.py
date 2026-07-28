import shutil
import time
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from ocr_service import extract_text, warmup
from pdf_service import iter_pdf_pages, get_page_count
from docx_service import docx_to_text
from txt_service import txt_to_text
from text_cleaner import clean_text
from logger_config import logger
from pdf_export import export_pdf
from txt_export import export_txt

app = FastAPI(
    title="Offline OCR API",
    version="2.0.0"
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

PAGES_DIR = UPLOAD_DIR / "pages"
PAGES_DIR.mkdir(exist_ok=True)

DOWNLOADS_DIR = Path("downloads")
DOWNLOADS_DIR.mkdir(exist_ok=True)

app.mount(
    "/downloads",
    StaticFiles(directory="downloads"),
    name="downloads"
)
app.mount(
    "/static",
    StaticFiles(directory="static"),
    name="static"
)

templates = Jinja2Templates(directory="templates")


@app.on_event("startup")
async def startup_event():
    # Load the OCR models once at startup instead of on the first request,
    # so the first user doesn't pay the (one-time) model load cost.
    logger.info("Warming up offline OCR engine (loading models)...")
    warmup()
    logger.info("Offline OCR engine ready.")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"request": request}
    )

@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.post("/ocr")
async def ocr(file: UploadFile = File(...)):

    start_time = time.time()

    try:

        original_filename = file.filename

        extension = Path(original_filename).suffix

        safe_filename = f"{uuid.uuid4().hex}{extension}"

        logger.info("=" * 80)
        logger.info("New OCR Request")
        logger.info(f"Original Filename: {original_filename}")
        logger.info(f"Internal Filename: {safe_filename}")
        logger.info(f"Content-Type: {file.content_type}")

        file_path = UPLOAD_DIR / safe_filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        pages_count = 1
        processed_pages = 0
        failed_pages = 0

        # =====================================================
        # PDF
        # =====================================================
        if (
            file.content_type == "application/pdf"
            or original_filename.lower().endswith(".pdf")
        ):

            logger.info("PDF detected")

            pages_count = get_page_count(str(file_path))

            logger.info(f"Pages: {pages_count}")

            all_text = []

            # Pages are rendered, OCR'd and deleted ONE AT A TIME so that
            # large PDFs (100 / 200 / 300+ pages) never require holding
            # every page image in memory or on disk at once.
            for index, image_path in enumerate(
                iter_pdf_pages(str(file_path), str(PAGES_DIR)),
                start=1
            ):

                logger.info(f"Processing page {index}/{pages_count}")

                try:

                    page_text = extract_text(image_path)
                    page_text = clean_text(page_text)

                    processed_pages += 1

                    logger.info(f"Page {index} completed")

                except Exception as e:

                    failed_pages += 1

                    logger.error(f"Page {index} failed : {e}")

                    page_text = "[OCR FAILED]"

                finally:

                    # Release the page image from disk as soon as we're
                    # done with it, keeping disk usage flat for very
                    # large documents.
                    Path(image_path).unlink(missing_ok=True)

                all_text.append(
                    f"\n\n========== PAGE {index} ==========\n\n{page_text}"
                )

            text = "".join(all_text)

        # =====================================================
        # DOCX
        # =====================================================
        elif (
            file.content_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            or original_filename.lower().endswith(".docx")
        ):

            logger.info("DOCX detected")

            text = docx_to_text(str(file_path))
            text = clean_text(text)

            processed_pages = 1

        # =====================================================
        # TXT
        # =====================================================
        elif (
            file.content_type == "text/plain"
            or original_filename.lower().endswith(".txt")
        ):

            logger.info("TXT detected")

            text = txt_to_text(str(file_path))
            text = clean_text(text)

            processed_pages = 1

        # =====================================================
        # IMAGE
        # =====================================================
        else:

            logger.info("Image detected")

            text = extract_text(str(file_path))
            text = clean_text(text)

            processed_pages = 1

        execution_time = round(time.time() - start_time, 2)

        logger.info("------------------------------------------")
        logger.info("OCR Finished")
        logger.info(f"Processed Pages : {processed_pages}")
        logger.info(f"Failed Pages    : {failed_pages}")
        logger.info(f"Execution Time  : {execution_time} sec")

        pdf_path = export_pdf(text, original_filename)
        txt_path = export_txt(text, original_filename)

        if file_path.exists():
            file_path.unlink()

        return {
            "success": True,
            "filename": original_filename,
            "content_type": file.content_type,
            "pages": pages_count,
            "processed_pages": processed_pages,
            "failed_pages": failed_pages,
            "execution_time": execution_time,
            "downloads": {
                "pdf": f"/downloads/{Path(pdf_path).name}",
                "txt": f"/downloads/{Path(txt_path).name}"
            },
            "text": text
        }

    except Exception as e:

        logger.exception("OCR FAILED COMPLETELY")

        if "file_path" in locals() and file_path.exists():
            file_path.unlink()

        error_message = str(e)

        raise HTTPException(
            status_code=500,
            detail=error_message
        )
