from __future__ import annotations

import logging
from pathlib import Path
from typing import List

from app.schemas.media import OCRResult

logger = logging.getLogger(__name__)


class OCRService:
    """Lazy PaddleOCR integration preserving exact original text.

    Safely reports `unavailable` if PaddleOCR hits a missing dependency or
    runtime ABI mismatch (e.g., NumPy 2.x vs PaddlePaddle).
    """

    def __init__(self) -> None:
        self._engine = None
        self._load_error: str | None = None

    def _get_engine(self):
        if self._engine is not None:
            return self._engine
        if self._load_error is not None:
            return None
        try:
            from paddleocr import PaddleOCR  # type: ignore

            self._engine = PaddleOCR(use_angle_cls=True, lang="en", show_log=False)
            return self._engine
        except Exception as exc:
            self._load_error = (
                f"PaddleOCR is unavailable in this environment ({type(exc).__name__}). "
                "Install compatible numpy<2 / protobuf<=3.20 or configure an external OCR service."
            )
            logger.warning(self._load_error)
            return None

    def extract_text(self, image_path: Path) -> OCRResult:
        engine = self._get_engine()
        if engine is None:
            return OCRResult(
                status="unavailable",
                provider="paddleocr",
                raw_text="",
                blocks=[],
                note=self._load_error,
            )

        try:
            raw = engine.ocr(str(image_path), cls=True)
            blocks: List[str] = []
            if raw and isinstance(raw, list):
                for page in raw:
                    if not page:
                        continue
                    for line in page:
                        if isinstance(line, (list, tuple)) and len(line) >= 2:
                            txt = line[1][0] if isinstance(line[1], (list, tuple)) else str(line[1])
                            cleaned = str(txt).strip()
                            if cleaned:
                                blocks.append(cleaned)
            joined = "\n".join(blocks)
            return OCRResult(
                status="completed" if blocks else "empty",
                provider="paddleocr",
                raw_text=joined,
                blocks=blocks,
            )
        except Exception as exc:
            logger.warning("OCR extraction failed: %s", exc)
            return OCRResult(
                status="error",
                provider="paddleocr",
                raw_text="",
                blocks=[],
                note=f"OCR failed: {exc}",
            )


ocr_service = OCRService()
