import re


def clean_text(text: str) -> str:
    """
    Clean OCR output while preserving paragraphs.
    """

    if not text:
        return ""

    # Normalize line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove trailing/leading spaces from every line
    lines = [line.strip() for line in text.split("\n")]

    text = "\n".join(lines)

    # Replace multiple spaces with one space
    text = re.sub(r"[ \t]+", " ", text)

    # Remove more than two blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    # Remove spaces before new lines
    text = re.sub(r" +\n", "\n", text)

    # Remove new lines at start/end
    text = text.strip()

    return text