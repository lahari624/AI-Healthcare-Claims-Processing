"""
OCR service. Two engines, selected via OCR_ENGINE / USE_PADDLE_OCR:

- "paddle"    : PaddleOCR (default), good general-purpose accuracy.
- "tesseract" : pytesseract fallback, requires the tesseract binary
                (TESSERACT_CMD).

PDFs are rasterized page-by-page via pdf2image (shells out to
poppler-utils) before OCR runs on each page image; results are
concatenated across pages.
"""
from __future__ import annotations

import logging
from pathlib import Path
import io
import fitz

from PIL import Image
from app.core.config import settings
from app.core.exceptions import OCRProcessingError

logger = logging.getLogger(__name__)

_paddle_ocr_instance = None


def _get_paddle_ocr():
    global _paddle_ocr_instance
    if _paddle_ocr_instance is None:
        from paddleocr import PaddleOCR

        _paddle_ocr_instance = PaddleOCR(use_angle_cls=True, lang=settings.OCR_LANGUAGE, show_log=False)
    return _paddle_ocr_instance


class OCRResult:
    def __init__(self, text: str, confidence: float, page_count: int):
        self.text = text
        self.confidence = confidence
        self.page_count = page_count


# def _images_from_path(file_path: str) -> list[Image.Image]:
#     ext = Path(file_path).suffix.lower()
#     if ext == ".pdf":
#         from pdf2image import convert_from_path

#         return convert_from_path(file_path, dpi=300)
#     return [Image.open(file_path).convert("RGB")]

def _images_from_path(file_path: str) -> list[Image.Image]:
    ext = Path(file_path).suffix.lower()

    if ext == ".pdf":
        images = []

        pdf = fitz.open(file_path)

        for page in pdf:
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
            img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
            images.append(img)

        pdf.close()

        return images

    return [Image.open(file_path).convert("RGB")]



def _ocr_with_paddle(images: list[Image.Image]) -> tuple[str, float]:
    import numpy as np

    engine = _get_paddle_ocr()
    all_text: list[str] = []
    confidences: list[float] = []

    for img in images:
        result = engine.ocr(np.array(img), cls=True)
        if not result or not result[0]:
            continue
        for line in result[0]:
            _, (text, conf) = line
            all_text.append(text)
            confidences.append(float(conf))

    full_text = "\n".join(all_text)
    avg_conf = sum(confidences) / len(confidences) if confidences else 0.0
    return full_text, avg_conf


def _ocr_with_tesseract(images: list[Image.Image]) -> tuple[str, float]:
    import pytesseract

    pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD
    all_text: list[str] = []
    confidences: list[float] = []

    for img in images:
        data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
        words = [w for w in data["text"] if w.strip()]
        confs = [float(c) for c, w in zip(data["conf"], data["text"]) if w.strip() and float(c) >= 0]
        all_text.append(" ".join(words))
        confidences.extend(confs)

    full_text = "\n".join(all_text)
    avg_conf = (sum(confidences) / len(confidences) / 100.0) if confidences else 0.0
    return full_text, avg_conf


def run_ocr(file_path: str) -> OCRResult:
    try:
        images = _images_from_path(file_path)
        if not images:
            raise OCRProcessingError("No pages/images could be read from the document")

        use_paddle = settings.OCR_ENGINE.lower() == "paddle" and settings.USE_PADDLE_OCR
        if use_paddle:
            try:
                text, conf = _ocr_with_paddle(images)
            except Exception as exc:  # noqa: BLE001
                logger.warning("PaddleOCR failed (%s), falling back to Tesseract", exc)
                text, conf = _ocr_with_tesseract(images)
        else:
            text, conf = _ocr_with_tesseract(images)

        if not text.strip():
            raise OCRProcessingError("OCR completed but no text was recognized in the document")

        return OCRResult(text=text, confidence=conf, page_count=len(images))
    except OCRProcessingError:
        raise
    except Exception as exc:  # noqa: BLE001
        logger.exception("OCR processing failed for %s", file_path)
        raise OCRProcessingError(f"OCR processing failed: {exc}") from exc
