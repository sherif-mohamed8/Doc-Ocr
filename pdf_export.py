from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display

from reportlab.lib.enums import TA_RIGHT, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate

DOWNLOADS_DIR = Path("downloads")
DOWNLOADS_DIR.mkdir(exist_ok=True)

# تسجيل الخط
pdfmetrics.registerFont(
    TTFont(
        "DejaVu",
        "DejaVuSans.ttf"
    )
)


def _fix_arabic(text: str) -> str:
    """
    Convert Arabic text to a displayable form in PDF.
    """
    reshaped = arabic_reshaper.reshape(text)
    return get_display(reshaped)


def export_pdf(text: str, filename: str):

    pdf_name = Path(filename).stem + ".pdf"

    pdf_path = DOWNLOADS_DIR / pdf_name

    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4
    )

    story = []

    arabic_style = ParagraphStyle(
        "Arabic",
        fontName="DejaVu",
        fontSize=12,
        leading=22,
        alignment=TA_RIGHT,
    )

    english_style = ParagraphStyle(
        "English",
        fontName="DejaVu",
        fontSize=12,
        leading=22,
        alignment=TA_LEFT,
    )

    for line in text.split("\n"):

        line = line.strip()

        if not line:
            continue

        safe = (
            line.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

        has_arabic = any(
            '\u0600' <= ch <= '\u06FF'
            for ch in safe
        )

        if has_arabic:

            safe = _fix_arabic(safe)

            story.append(
                Paragraph(
                    safe,
                    arabic_style
                )
            )

        else:

            story.append(
                Paragraph(
                    safe,
                    english_style
                )
            )

    document.build(story)

    return str(pdf_path)