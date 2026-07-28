from docx import Document
from pathlib import Path


def docx_to_text(docx_path: str):

    doc = Document(docx_path)

    paragraphs = []

    for paragraph in doc.paragraphs:

        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    return "\n".join(paragraphs)