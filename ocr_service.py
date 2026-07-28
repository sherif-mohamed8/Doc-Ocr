"""
Fully offline OCR engine based on Surya OCR.

Replaces the previous Gemini-based implementation (gemini_service.py).

- No API keys
- No internet connection required at runtime
- No usage quotas
- Supports Arabic, English and mixed Arabic/English documents
  (language is auto-detected per line, no lang list required)

Models are downloaded once at Docker BUILD time (see Dockerfile) and
cached inside the image, so nothing is downloaded at request time.

The detection + recognition models are loaded lazily, once, and then
reused for every request (loading them is the expensive part).
"""

import gc
from typing import Optional

from PIL import Image

from surya.detection import DetectionPredictor
from surya.recognition import RecognitionPredictor

from logger_config import logger

_detection_predictor: Optional[DetectionPredictor] = None
_recognition_predictor: Optional[RecognitionPredictor] = None


def _get_predictors():
    """
    Lazily load the Surya models (singleton).
    Loading happens once per process and is reused for every request.
    """

    global _detection_predictor, _recognition_predictor

    if _detection_predictor is None:
        logger.info("Loading Surya detection model (offline, first use)...")
        _detection_predictor = DetectionPredictor()
        logger.info("Surya detection model loaded.")

    if _recognition_predictor is None:
        logger.info("Loading Surya recognition model (offline, first use)...")
        _recognition_predictor = RecognitionPredictor()
        logger.info("Surya recognition model loaded.")

    return _detection_predictor, _recognition_predictor


def warmup():
    """
    Force-load both models. Called once at application startup so the
    first real request isn't slowed down by model loading.
    """

    _get_predictors()


def extract_text(image_path: str) -> str:
    """
    Run fully offline OCR on a single image (page) and return plain text.

    Works for standalone images (jpg/png/...) and for individual PDF
    pages that were already rasterized to PNG by pdf_service.

    Arabic, English, and mixed Arabic/English text are all supported
    automatically - Surya detects the script per text line, so no
    language hint is required.
    """

    detection_predictor, recognition_predictor = _get_predictors()

    image = Image.open(image_path).convert("RGB")

    try:

        predictions = recognition_predictor(
            [image],
            [None],  # None = automatic language detection (Arabic + English + mixed)
            detection_predictor,
        )

        result = predictions[0]

        lines = [
            line.text.strip()
            for line in result.text_lines
            if line.text and line.text.strip()
        ]

        return "\n".join(lines)

    finally:

        # Release the page image and any intermediate tensors immediately
        # so memory does not accumulate across large, multi-page PDFs.
        image.close()
        del image
        gc.collect()
