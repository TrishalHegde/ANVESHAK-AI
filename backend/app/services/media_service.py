from __future__ import annotations

import hashlib
import logging
import os
import secrets
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from app.core.config import get_settings
from app.schemas.media import MediaMetadata, MediaType

logger = logging.getLogger(__name__)

# Allowed MIME types and magic byte signatures
IMAGE_SIGNATURES: Dict[str, str] = {
    "jpeg": "image/jpeg",
    "png": "image/png",
    "webp": "image/webp",
}

VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm"}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


class MediaValidationError(ValueError):
    """Raised when an uploaded media file fails security or format validation."""


def detect_media_signature(header: bytes) -> Tuple[Optional[MediaType], Optional[str], Optional[str]]:
    """Validate file type strictly from magic-byte signatures (never trust filenames alone).

    Returns (media_type, mime_type, safe_extension).
    """
    if len(header) < 12:
        return None, None, None

    # JPEG: FF D8 FF
    if header.startswith(b"\xff\xd8\xff"):
        return "image", "image/jpeg", ".jpg"

    # PNG: 89 50 4E 47 0D 0A 1A 0A
    if header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image", "image/png", ".png"

    # WEBP: RIFF....WEBP
    if header[0:4] == b"RIFF" and header[8:12] == b"WEBP":
        return "image", "image/webp", ".webp"

    # WEBM (Matroska EBML): 1A 45 DF A3
    if header.startswith(b"\x1a\x45\xdf\xa3"):
        return "video", "video/webm", ".webm"

    # MP4 / MOV (ISO BMFF): ....ftyp
    if header[4:8] == b"ftyp":
        brand = header[8:12].decode("ascii", errors="ignore").lower()
        if brand.startswith("qt"):
            return "video", "video/quicktime", ".mov"
        return "video", "video/mp4", ".mp4"

    return None, None, None


def get_storage_dir() -> Path:
    settings = get_settings()
    base = Path(settings.media_storage_dir).resolve()
    base.mkdir(parents=True, exist_ok=True)
    return base


def save_secure_temp_file(content: bytes, safe_ext: str) -> Path:
    """Write uploaded bytes to a randomized filename inside the isolated temp storage dir."""
    storage_dir = get_storage_dir()
    token = secrets.token_hex(16)
    safe_name = f"media_{token}{safe_ext}"
    dest = (storage_dir / safe_name).resolve()

    # Path traversal guard
    if storage_dir not in dest.parents:
        raise MediaValidationError("Invalid storage destination path.")

    dest.write_bytes(content)
    return dest


def cleanup_temp_file(path: Optional[Path]) -> None:
    if path is None:
        return
    try:
        if path.exists() and path.is_file():
            path.unlink()
    except Exception as exc:
        logger.debug("Temp cleanup failed for %s: %s", path, exc)


def compute_sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def compute_dhash_pillow(image_path: Path, hash_size: int = 8) -> Optional[str]:
    """Compute a real 64-bit difference perceptual hash (dHash) using Pillow."""
    try:
        from PIL import Image, ImageOps

        with Image.open(image_path) as img:
            normalized = ImageOps.exif_transpose(img).convert("L")
            resized = normalized.resize(
                (hash_size + 1, hash_size), Image.Resampling.LANCZOS
            )
            pixels = list(resized.getdata())
            diff_bits = []
            for row in range(hash_size):
                row_start = row * (hash_size + 1)
                for col in range(hash_size):
                    diff_bits.append(1 if pixels[row_start + col] > pixels[row_start + col + 1] else 0)
            value = 0
            for bit in diff_bits:
                value = (value << 1) | bit
            return f"{value:016x}"
    except Exception as exc:
        logger.debug("dHash computation failed: %s", exc)
        return None


def extract_image_metadata(path: Path, mime_type: str) -> MediaMetadata:
    """Validate image, normalize orientation check, extract dimensions, EXIF, SHA-256 & dHash."""
    file_size = path.stat().st_size
    sha256 = compute_sha256(path)
    phash = compute_dhash_pillow(path)

    width: Optional[int] = None
    height: Optional[int] = None
    exif_summary: Dict[str, Any] = {}
    exif_available = False
    note: Optional[str] = None

    try:
        from PIL import ExifTags, Image, ImageOps

        with Image.open(path) as img:
            img.verify()
        with Image.open(path) as img:
            normalized = ImageOps.exif_transpose(img)
            width, height = normalized.size
            raw_exif = img.getexif()
            if raw_exif:
                exif_available = True
                for tag_id, value in list(raw_exif.items())[:20]:
                    tag_name = str(ExifTags.TAGS.get(tag_id, tag_id))
                    if tag_name in (
                        "Make",
                        "Model",
                        "Software",
                        "DateTime",
                        "DateTimeOriginal",
                        "Orientation",
                        "Artist",
                    ):
                        exif_summary[tag_name] = str(value)[:160]
    except Exception as exc:
        logger.warning("Image metadata extraction limited: %s", exc)
        note = "Image header could not be fully parsed for dimensions/EXIF."

    if not exif_available and note is None:
        note = (
            "No EXIF metadata found. Social media and messaging apps routinely strip metadata; "
            "absence of metadata does NOT prove manipulation."
        )

    return MediaMetadata(
        media_type="image",
        mime_type=mime_type,
        file_size_bytes=file_size,
        sha256_hash=sha256,
        perceptual_hash=phash,
        width=width,
        height=height,
        exif_available=exif_available,
        exif_summary=exif_summary,
        metadata_note=note,
    )


def validate_upload(content: bytes, expected_media_type: Optional[MediaType] = None) -> Tuple[MediaType, str, str]:
    """Validate uploaded bytes against signatures and configured size limits."""
    settings = get_settings()
    if not content:
        raise MediaValidationError("Uploaded file is empty.")

    media_type, mime_type, safe_ext = detect_media_signature(content[:32])
    if not media_type or not mime_type or not safe_ext:
        raise MediaValidationError(
            "Unsupported or unrecognized file signature. Allowed formats: "
            "JPG, PNG, WEBP images and MP4, MOV, WEBM videos."
        )

    if expected_media_type and media_type != expected_media_type:
        raise MediaValidationError(
            f"Expected {expected_media_type} file, but file signature indicates {media_type}."
        )

    if media_type == "image" and len(content) > settings.max_image_bytes:
        raise MediaValidationError(
            f"Image exceeds maximum allowed size of {settings.max_image_bytes // (1024 * 1024)} MB."
        )
    if media_type == "video" and len(content) > settings.max_video_bytes:
        raise MediaValidationError(
            f"Video exceeds maximum allowed size of {settings.max_video_bytes // (1024 * 1024)} MB."
        )

    return media_type, mime_type, safe_ext
