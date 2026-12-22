from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import httpx

from app.core.config import get_settings
from app.schemas.authenticity import (
    DetectorFinding,
    MediaAuthenticityReport,
    ProvenanceReport,
)
from app.schemas.media import MediaMetadata

logger = logging.getLogger(__name__)


class ForensicService:
    """Honest provenance (C2PA/EXIF) and synthetic-media/deepfake detector wrapper.

    STRICT RULES:
    - Never invent detection scores or fake detectors using LLM text guesses.
    - When specialized detectors are unavailable, return `NOT_ASSESSED`.
    - Absence of manipulation signals must NEVER automatically return `AUTHENTICITY_SUPPORTED`.
    """

    def inspect_c2pa(self, file_path: Path, media_info: MediaMetadata) -> ProvenanceReport:
        try:
            import c2pa  # type: ignore

            reader = c2pa.Reader(str(file_path))
            manifest = reader.get_active_manifest()
            if manifest:
                return ProvenanceReport(
                    c2pa_status="VALID",
                    tool_used="c2pa-python",
                    issuer=str(manifest.get("claim_generator", "")) or None,
                    editing_history=[],
                    notes="Active C2PA Content Credentials manifest found.",
                )
            return ProvenanceReport(
                c2pa_status="ABSENT",
                tool_used="c2pa-python",
                notes=(
                    "No C2PA Content Credentials manifest present. "
                    "Absence of credentials does NOT prove manipulation."
                ),
            )
        except ImportError:
            status = "ABSENT" if media_info.exif_available else "UNAVAILABLE"
            return ProvenanceReport(
                c2pa_status=status,  # type: ignore[arg-type]
                tool_used="exif_fallback_inspector",
                notes=(
                    "Optional `c2pa-python` library is not installed; C2PA cryptographic validation "
                    "was not performed. Absence of Content Credentials does NOT prove manipulation."
                ),
            )
        except Exception as exc:
            err_text = str(exc)
            if "ManifestNotFound" in err_text or "no JUMBF" in err_text.lower():
                return ProvenanceReport(
                    c2pa_status="ABSENT",
                    tool_used="c2pa-python",
                    notes=(
                        "No C2PA Content Credentials manifest (JUMBF data) was found in this file. "
                        "Absence of credentials does NOT prove manipulation or AI generation."
                    ),
                )
            logger.debug("C2PA inspection failed: %s", exc)
            return ProvenanceReport(
                c2pa_status="UNAVAILABLE",
                tool_used="c2pa-python",
                notes=f"Could not read C2PA credentials: {exc}",
            )

    def assess_authenticity(
        self,
        file_path: Path,
        media_info: MediaMetadata,
        frame_paths: Optional[List[Path]] = None,
    ) -> MediaAuthenticityReport:
        settings = get_settings()
        provenance = self.inspect_c2pa(file_path, media_info)

        findings: List[DetectorFinding] = []
        limitations: List[str] = [
            "Automated media authenticity detectors have known false-positive and false-negative rates.",
            "Social media recompression routinely strips EXIF/C2PA metadata; missing metadata does not prove fabrication.",
        ]

        # Real container / encoder metadata inspection (honest provenance signal, never a neural score)
        meta_blob = " ".join(f"{k}:{v}" for k, v in (media_info.exif_summary or {}).items()).lower()
        ai_markers = [
            marker
            for marker in ("sora", "veo", "runway", "kling", "pika", "midjourney", "firefly", "stable diffusion", "dall-e", "heygen", "synthesia")
            if marker in meta_blob
        ]
        if ai_markers:
            findings.append(
                DetectorFinding(
                    detection_method="container_and_encoder_metadata_inspection",
                    model_or_tool="ffmpeg_and_exif_parser",
                    result="SYNTHETIC_MEDIA_SUSPECTED",
                    confidence_score=None,
                    limitations=(
                        f"Metadata references known generative AI tool(s): {', '.join(ai_markers)}. "
                        "Metadata tags can be edited or stripped and are not standalone cryptographic proof."
                    ),
                )
            )
        elif media_info.exif_summary:
            enc = media_info.exif_summary.get("encoder") or "unknown"
            findings.append(
                DetectorFinding(
                    detection_method="container_and_encoder_metadata_inspection",
                    model_or_tool="ffmpeg_and_exif_parser",
                    result="INCONCLUSIVE",
                    confidence_score=None,
                    limitations=(
                        f"Encoder/metadata detected ({enc}). No explicit generative-AI tool marker found in container tags, "
                        "which does NOT confirm authenticity because re-encoding (e.g., Lavf/libx264) removes origin markers."
                    ),
                )
            )

        # Specialized AI-generated / deepfake detector integration (Sightengine)
        api_user = settings.sightengine_api_user.strip()
        api_secret = (settings.sightengine_api_secret or settings.forensic_api_key).strip()

        if api_secret and not api_user:
            findings.append(
                DetectorFinding(
                    detection_method="sightengine_ai_and_deepfake_detection",
                    model_or_tool="sightengine",
                    result="NOT_ASSESSED",
                    confidence_score=None,
                    limitations=(
                        "SIGHTENGINE_API_SECRET is configured, but SIGHTENGINE_API_USER is missing. "
                        "Sightengine requires both api_user and api_secret to authenticate."
                    ),
                )
            )
            limitations.append(
                "Add SIGHTENGINE_API_USER to backend/.env (from dashboard.sightengine.com/api-credentials) to enable live detection."
            )
            overall = "NOT_ASSESSED"
            ai_label = "NOT_ASSESSED"
            manip_label = "NOT_ASSESSED"
            summary = (
                "Sightengine detection could not run because SIGHTENGINE_API_USER is not set in backend/.env. "
                "Add your api_user alongside api_secret and restart the backend."
            )
        elif api_user and api_secret:
            se_findings, overall, ai_label, manip_label, summary = self._run_sightengine(
                file_path=file_path,
                media_info=media_info,
                api_user=api_user,
                api_secret=api_secret,
                frame_paths=frame_paths,
            )
            findings.extend(se_findings)
        else:
            findings.append(
                DetectorFinding(
                    detection_method="synthetic_media_and_deepfake_detection",
                    model_or_tool="none_configured",
                    result="NOT_ASSESSED",
                    confidence_score=None,
                    limitations=(
                        "No specialized AI-generation or deepfake detection model/API is configured "
                        "(set SIGHTENGINE_API_USER and SIGHTENGINE_API_SECRET). "
                        "ANVESHAK AI does not fake detection scores using text LLMs."
                    ),
                )
            )
            limitations.append(
                "No specialized deepfake/AI-image detector is currently configured; authenticity is NOT_ASSESSED."
            )
            overall = "NOT_ASSESSED"
            ai_label = "NOT_ASSESSED"
            manip_label = "NOT_ASSESSED"
            summary = (
                "Media authenticity could not be conclusively assessed because no specialized "
                "deepfake/AI-generation detector is configured on this server. "
                "Metadata and provenance checks alone cannot confirm authenticity."
            )

        return MediaAuthenticityReport(
            overall_label=overall,  # type: ignore[arg-type]
            ai_generation_label=ai_label,  # type: ignore[arg-type]
            manipulation_label=manip_label,  # type: ignore[arg-type]
            provenance=provenance,
            detector_findings=findings,
            limitations=limitations,
            summary=summary,
        )

    def _run_sightengine(
        self,
        *,
        file_path: Path,
        media_info: MediaMetadata,
        api_user: str,
        api_secret: str,
        frame_paths: Optional[List[Path]] = None,
    ) -> Tuple[List[DetectorFinding], str, str, str, str]:
        """Run real Sightengine `genai,deepfake` detection for images and videos."""
        is_video = media_info.media_type == "video"
        endpoint = (
            "https://api.sightengine.com/1.0/video/check-sync.json"
            if is_video
            else "https://api.sightengine.com/1.0/check.json"
        )
        timeout = 90.0 if is_video else 30.0

        try:
            with file_path.open("rb") as f:
                files = {"media": (file_path.name, f, media_info.mime_type)}
                data = {
                    "models": "genai,deepfake",
                    "api_user": api_user,
                    "api_secret": api_secret,
                }
                with httpx.Client(timeout=timeout) as client:
                    resp = client.post(endpoint, data=data, files=files)
            payload: Dict[str, Any] = resp.json() if resp.content else {}
        except Exception as exc:
            logger.warning("Sightengine request failed: %s", exc)
            return (
                [
                    DetectorFinding(
                        detection_method="sightengine_ai_and_deepfake_detection",
                        model_or_tool="sightengine/genai,deepfake",
                        result="INCONCLUSIVE",
                        confidence_score=None,
                        limitations=f"Sightengine API request failed: {exc}",
                    )
                ],
                "INCONCLUSIVE",
                "INCONCLUSIVE",
                "INCONCLUSIVE",
                f"Sightengine API call failed ({exc}); authenticity remains INCONCLUSIVE.",
            )

        if resp.status_code >= 400 or payload.get("status") != "success":
            err_msg = (payload.get("error") or {}).get("message") or f"HTTP {resp.status_code}"
            # If Sightengine Video Analysis isn't included in the user's plan, fall back to
            # analyzing up to 3 extracted keyframes via Sightengine's Image endpoint.
            if is_video and frame_paths and ("video analysis" in err_msg.lower() or "free plan" in err_msg.lower()):
                return self._run_sightengine_on_frames(
                    frame_paths=frame_paths[:3],
                    api_user=api_user,
                    api_secret=api_secret,
                )
            logger.warning("Sightengine error: %s", err_msg)
            return (
                [
                    DetectorFinding(
                        detection_method="sightengine_ai_and_deepfake_detection",
                        model_or_tool="sightengine/genai,deepfake",
                        result="INCONCLUSIVE",
                        confidence_score=None,
                        limitations=f"Sightengine API returned an error: {err_msg}",
                    )
                ],
                "INCONCLUSIVE",
                "INCONCLUSIVE",
                "INCONCLUSIVE",
                f"Sightengine could not complete detection: {err_msg}.",
            )

        # Extract genuine scores from response (single image vs video frame list)
        ai_score: Optional[float] = None
        df_score: Optional[float] = None
        sample_note = ""

        if is_video:
            frames = ((payload.get("data") or {}).get("frames")) or []
            ai_scores = [
                float(fr["type"]["ai_generated"])
                for fr in frames
                if isinstance(fr.get("type"), dict) and fr["type"].get("ai_generated") is not None
            ]
            df_scores = [
                float(fr["type"]["deepfake"])
                for fr in frames
                if isinstance(fr.get("type"), dict) and fr["type"].get("deepfake") is not None
            ]
            if ai_scores:
                ai_score = round(max(ai_scores), 4)
            if df_scores:
                df_score = round(max(df_scores), 4)
            sample_note = f"Peak score across {len(frames)} analyzed video frame(s)."
        else:
            t_scores = payload.get("type") or {}
            if t_scores.get("ai_generated") is not None:
                ai_score = round(float(t_scores["ai_generated"]), 4)
            if t_scores.get("deepfake") is not None:
                df_score = round(float(t_scores["deepfake"]), 4)
            sample_note = "Single image analysis."

        def _classify(score: Optional[float], positive_label: str) -> str:
            if score is None:
                return "INCONCLUSIVE"
            if score >= 0.65:
                return positive_label
            # Never auto-return AUTHENTICITY_SUPPORTED merely because detector didn't trigger
            return "INCONCLUSIVE"

        ai_label = _classify(ai_score, "SYNTHETIC_MEDIA_SUSPECTED")
        manip_label = _classify(df_score, "MANIPULATION_DETECTED")

        if ai_label == "SYNTHETIC_MEDIA_SUSPECTED":
            overall = "SYNTHETIC_MEDIA_SUSPECTED"
        elif manip_label == "MANIPULATION_DETECTED":
            overall = "MANIPULATION_DETECTED"
        else:
            overall = "INCONCLUSIVE"

        out_findings: List[DetectorFinding] = []
        if ai_score is not None:
            out_findings.append(
                DetectorFinding(
                    detection_method="ai_generated_media_detection",
                    model_or_tool="sightengine/genai",
                    result=ai_label,  # type: ignore[arg-type]
                    confidence_score=ai_score,
                    limitations=f"{sample_note} Probabilistic score; verify alongside provenance and context.",
                )
            )
        if df_score is not None:
            out_findings.append(
                DetectorFinding(
                    detection_method="deepfake_manipulation_detection",
                    model_or_tool="sightengine/deepfake",
                    result=manip_label,  # type: ignore[arg-type]
                    confidence_score=df_score,
                    limitations=f"{sample_note} Probabilistic score; absence of detection does not guarantee authenticity.",
                )
            )
        if not out_findings:
            out_findings.append(
                DetectorFinding(
                    detection_method="sightengine_ai_and_deepfake_detection",
                    model_or_tool="sightengine/genai,deepfake",
                    result="INCONCLUSIVE",
                    confidence_score=None,
                    limitations="Sightengine returned no numeric genai/deepfake scores for this media.",
                )
            )

        summary_parts = []
        if ai_score is not None:
            summary_parts.append(f"AI-generated score: {ai_score:.2f}")
        if df_score is not None:
            summary_parts.append(f"Deepfake score: {df_score:.2f}")
        score_text = ", ".join(summary_parts) if summary_parts else "No score returned"

        if overall == "SYNTHETIC_MEDIA_SUSPECTED":
            summary = f"Sightengine flagged this media as potentially AI-generated ({score_text})."
        elif overall == "MANIPULATION_DETECTED":
            summary = f"Sightengine flagged potential deepfake manipulation ({score_text})."
        else:
            summary = (
                f"Sightengine did not reach the threshold for suspected synthetic/deepfake media ({score_text}). "
                "Per ANVESHAK AI policy, a low score alone is reported as INCONCLUSIVE rather than proof of authenticity."
            )

        return out_findings, overall, ai_label, manip_label, summary

    def _run_sightengine_on_frames(
        self,
        *,
        frame_paths: List[Path],
        api_user: str,
        api_secret: str,
    ) -> Tuple[List[DetectorFinding], str, str, str, str]:
        """Analyze sampled video keyframes using Sightengine's Image endpoint."""
        ai_scores: List[float] = []
        df_scores: List[float] = []

        with httpx.Client(timeout=30.0) as client:
            for fp in frame_paths:
                if not fp.exists():
                    continue
                try:
                    with fp.open("rb") as f:
                        resp = client.post(
                            "https://api.sightengine.com/1.0/check.json",
                            data={
                                "models": "genai,deepfake",
                                "api_user": api_user,
                                "api_secret": api_secret,
                            },
                            files={"media": (fp.name, f, "image/jpeg")},
                        )
                    payload = resp.json() if resp.content else {}
                    if resp.status_code < 400 and payload.get("status") == "success":
                        t_scores = payload.get("type") or {}
                        if t_scores.get("ai_generated") is not None:
                            ai_scores.append(float(t_scores["ai_generated"]))
                        if t_scores.get("deepfake") is not None:
                            df_scores.append(float(t_scores["deepfake"]))
                except Exception as exc:
                    logger.debug("Frame Sightengine check failed for %s: %s", fp.name, exc)

        ai_score = round(max(ai_scores), 4) if ai_scores else None
        df_score = round(max(df_scores), 4) if df_scores else None

        ai_label = (
            "SYNTHETIC_MEDIA_SUSPECTED"
            if (ai_score is not None and ai_score >= 0.65)
            else "INCONCLUSIVE"
        )
        manip_label = (
            "MANIPULATION_DETECTED"
            if (df_score is not None and df_score >= 0.65)
            else "INCONCLUSIVE"
        )

        if ai_label == "SYNTHETIC_MEDIA_SUSPECTED":
            overall = "SYNTHETIC_MEDIA_SUSPECTED"
        elif manip_label == "MANIPULATION_DETECTED":
            overall = "MANIPULATION_DETECTED"
        else:
            overall = "INCONCLUSIVE"

        note = (
            f"Peak score across {len(ai_scores or df_scores)} sampled video keyframe(s) via "
            "Sightengine Image API (Sightengine Video Analysis requires a paid plan; "
            "keyframe-only checks do not assess temporal motion or audio)."
        )
        findings: List[DetectorFinding] = []
        if ai_score is not None:
            findings.append(
                DetectorFinding(
                    detection_method="ai_generated_keyframe_detection",
                    model_or_tool="sightengine/genai",
                    result=ai_label,  # type: ignore[arg-type]
                    confidence_score=ai_score,
                    limitations=note,
                )
            )
        if df_score is not None:
            findings.append(
                DetectorFinding(
                    detection_method="deepfake_keyframe_detection",
                    model_or_tool="sightengine/deepfake",
                    result=manip_label,  # type: ignore[arg-type]
                    confidence_score=df_score,
                    limitations=note,
                )
            )
        if not findings:
            findings.append(
                DetectorFinding(
                    detection_method="ai_generated_keyframe_detection",
                    model_or_tool="sightengine/genai,deepfake",
                    result="INCONCLUSIVE",
                    confidence_score=None,
                    limitations="No keyframe scores could be retrieved from Sightengine.",
                )
            )

        summary_parts = []
        if ai_score is not None:
            summary_parts.append(f"AI-generated peak score: {ai_score:.2f}")
        if df_score is not None:
            summary_parts.append(f"Deepfake peak score: {df_score:.2f}")
        score_text = ", ".join(summary_parts) if summary_parts else "No scores returned"
        summary = (
            f"Keyframe Sightengine analysis ({score_text}). {note}"
            if overall != "INCONCLUSIVE"
            else f"Keyframe Sightengine analysis did not cross the threshold ({score_text}); reported as INCONCLUSIVE rather than assuming authenticity."
        )
        return findings, overall, ai_label, manip_label, summary


forensic_service = ForensicService()
