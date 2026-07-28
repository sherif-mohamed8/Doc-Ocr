"""
Smoke test for the offline OCR engine.
Replaces test_paddle.py (PaddleOCR is no longer used).

Run with: python test_ocr.py path/to/image.png
"""

import sys

from ocr_service import extract_text


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: python test_ocr.py <path_to_image>")
        sys.exit(1)

    image_path = sys.argv[1]

    text = extract_text(image_path)

    print("Offline OCR engine loaded and ran successfully.")
    print("-" * 60)
    print(text)
