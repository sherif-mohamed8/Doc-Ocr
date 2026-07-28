import gc
from pathlib import Path
from typing import Generator

import fitz

# Rendering resolution for PDF -> image conversion.
# 300 dpi gives the best OCR accuracy but is heavier for very large PDFs.
# Kept as a constant (not an env var) to preserve previous behavior.
RENDER_DPI = 300


def get_page_count(pdf_path: str) -> int:
    """
    Return the number of pages in a PDF without rendering anything.
    """

    doc = fitz.open(pdf_path)

    try:
        return len(doc)
    finally:
        doc.close()


def pdf_to_images(pdf_path: str, output_dir: str):
    """
    Convert every page of a PDF to PNG images and return all paths.

    Kept for backward compatibility (used by test_pdf.py and anywhere
    the full list of pages is needed up front). For large PDFs, prefer
    iter_pdf_pages(), which processes and releases one page at a time.
    """

    return list(iter_pdf_pages(pdf_path, output_dir))


def iter_pdf_pages(pdf_path: str, output_dir: str) -> Generator[str, None, None]:
    """
    Convert a PDF to images one page at a time (generator).

    Only a single rendered page is ever held in memory. Each page's
    pixmap is written to disk and released (page + pixmap dereferenced,
    garbage collected) before the next page is rendered. This keeps
    memory usage flat regardless of PDF size (100, 200, 300+ pages).

    The caller is responsible for deleting the yielded PNG from disk
    once it has been processed (app.py does this immediately after OCR).
    """

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(pdf_path)

    try:

        page_count = len(doc)

        for page_number in range(page_count):

            page = doc.load_page(page_number)

            pix = page.get_pixmap(dpi=RENDER_DPI)

            image_file = output_path / f"page_{page_number + 1}.png"

            pix.save(image_file)

            # Release this page's resources before moving to the next one.
            pix = None
            page = None
            gc.collect()

            yield str(image_file)

    finally:
        doc.close()
