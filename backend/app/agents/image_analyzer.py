from __future__ import annotations

from pathlib import Path
from typing import Tuple

from app.schemas.media import MediaMetadata, OCRResult, VisualObservation
from app.services.media_service import extract_image_metadata
from app.services.ocr_service import ocr_service
from app.services.vision_service import vision_service


def analyze_image(
    image_path: Path,
    mime_type: str,
) -> Tuple[MediaMetadata, OCRResult, VisualObservation]:
    """Run Stage 1-3 image analysis: metadata/hash, OCR, and observable vision description."""
    metadata = extract_image_metadata(image_path, mime_type)
    ocr = ocr_service.extract_text(image_path)
    vision = vision_service.analyze_image(image_path, mime_type)
    return metadata, ocr, vision
