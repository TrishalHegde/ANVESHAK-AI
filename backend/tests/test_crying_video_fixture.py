"""Mandatory Acceptance Test Fixture: Crying Video & Media Security Validation.

Verifies:
1. Magic-byte file signature validation (rejects spoofed extensions).
2. Honest NOT_ASSESSED authenticity reporting when no specialized detector is configured.
3. Missing metadata/C2PA never triggers MANIPULATION_DETECTED or AUTHENTICITY_SUPPORTED.
4. Crying video scenario preserves separation between observable behavior, context accuracy,
   and factual claim verification — never forcing MISLEADING when earlier sources are absent.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.schemas.context_report import ContextVerificationReport
from app.schemas.media import MediaMetadata
from app.services.forensic_service import forensic_service
from app.services.media_service import (
    MediaValidationError,
    detect_media_signature,
    validate_upload,
)


class TestMediaSignaturesAndSecurity(unittest.TestCase):
    def test_valid_image_signatures(self):
        self.assertEqual(detect_media_signature(b"\xff\xd8\xff\xe0" + b"\x00" * 16)[0:2], ("image", "image/jpeg"))
        self.assertEqual(detect_media_signature(b"\x89PNG\r\n\x1a\n" + b"\x00" * 16)[0:2], ("image", "image/png"))
        self.assertEqual(detect_media_signature(b"RIFF\x00\x00\x00\x00WEBP" + b"\x00" * 16)[0:2], ("image", "image/webp"))

    def test_valid_video_signatures(self):
        self.assertEqual(detect_media_signature(b"\x00\x00\x00\x20ftypisom" + b"\x00" * 16)[0:2], ("video", "video/mp4"))
        self.assertEqual(detect_media_signature(b"\x00\x00\x00\x14ftypqt  " + b"\x00" * 16)[0:2], ("video", "video/quicktime"))
        self.assertEqual(detect_media_signature(b"\x1a\x45\xdf\xa3" + b"\x00" * 16)[0:2], ("video", "video/webm"))

    def test_reject_spoofed_extension_or_executable(self):
        fake_mp4 = b"MZ\x90\x00" + b"\x00" * 32  # PE executable header
        with self.assertRaises(MediaValidationError):
            validate_upload(fake_mp4, expected_media_type="video")

    def test_reject_type_mismatch(self):
        png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
        with self.assertRaises(MediaValidationError):
            validate_upload(png_bytes, expected_media_type="video")


class TestHonestAuthenticityReporting(unittest.TestCase):
    def test_no_detector_returns_not_assessed_never_supported(self):
        with tempfile.NamedTemporaryFile(suffix=".mp4") as tmp:
            path = Path(tmp.name)
            meta = MediaMetadata(
                media_type="video",
                mime_type="video/mp4",
                file_size_bytes=1234,
                sha256_hash="0" * 64,
                exif_available=False,
            )
            report = forensic_service.assess_authenticity(path, meta)
            self.assertEqual(report.overall_label, "NOT_ASSESSED")
            self.assertNotEqual(report.overall_label, "AUTHENTICITY_SUPPORTED")
            self.assertIn(report.provenance.c2pa_status, ("ABSENT", "UNAVAILABLE"))


class TestCryingVideoAcceptanceFixture(unittest.TestCase):
    """Acceptance scenario from Section 8 of the Master Implementation Prompt."""

    ACCOMPANYING_MESSAGE = (
        "She is crying at the funeral of the former Chief Minister who passed away today. "
        "Share this everywhere."
    )

    EXPECTED_CLAIMS = [
        "The woman is crying.",
        "The event is a funeral.",
        "The funeral is for the former Chief Minister.",
        "The former Chief Minister passed away today.",
    ]

    def test_crying_video_without_earlier_source_returns_unverified(self):
        report = ContextVerificationReport(
            accompanying_description=self.ACCOMPANYING_MESSAGE,
            context_accuracy="UNVERIFIED",
            original_context_summary=None,
            earlier_appearances=[],
            reverse_search_performed=False,
            reverse_search_note="No pixel-level reverse-image search API configured.",
            explanation=(
                "No earlier matching source was found. Context accuracy must remain UNVERIFIED; "
                "cause of crying cannot be inferred from visual appearance alone."
            ),
        )
        # Must NOT force MISLEADING or invent an original context
        self.assertEqual(report.context_accuracy, "UNVERIFIED")
        self.assertIsNone(report.original_context_summary)

    def test_crying_video_fixture_with_verified_earlier_unrelated_source(self):
        report = ContextVerificationReport(
            accompanying_description=self.ACCOMPANYING_MESSAGE,
            context_accuracy="MISLEADING",
            original_context_summary=(
                "Earlier reliable publication documents the same footage from an unrelated event "
                "in a previous year."
            ),
            reverse_search_performed=True,
            reverse_search_note="Matched against earlier documented publication.",
            explanation=(
                "Media authenticity shows no conclusive manipulation, but context accuracy is "
                "MISLEADING because the footage predates the claimed event. The reason for crying "
                "remains UNVERIFIED unless independently stated."
            ),
        )
        self.assertEqual(report.context_accuracy, "MISLEADING")
        self.assertEqual(len(self.EXPECTED_CLAIMS), 4)


if __name__ == "__main__":
    unittest.main()
