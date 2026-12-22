from __future__ import annotations

import shutil
from pathlib import Path
from typing import List, Tuple

from app.schemas.media import (
    AudioTranscript,
    CrossModalSignal,
    MediaMetadata,
    OCRResult,
    VideoTimelineEntry,
    VisualObservation,
)
from app.services.audio_service import audio_service
from app.services.ocr_service import ocr_service
from app.services.video_processor import (
    extract_audio_track,
    extract_video_frames,
    probe_video_metadata,
)
from app.services.vision_service import vision_service


def _transcript_excerpt_for_ts(transcript: AudioTranscript, ts: float, window: float = 5.0) -> str:
    if transcript.status != "completed" or not transcript.segments:
        return ""
    matched = [
        seg.text
        for seg in transcript.segments
        if seg.start_seconds <= ts + window and seg.end_seconds >= max(0.0, ts - window)
    ]
    return " ".join(matched).strip()


def _detect_cross_modal_signals(
    accompanying_message: str,
    transcript: AudioTranscript,
    combined_ocr: str,
    visual_description: str,
) -> List[CrossModalSignal]:
    """Generate honest cross-modal investigation signals (never conclusive proof)."""
    signals: List[CrossModalSignal] = []

    if transcript.status == "no_audio" and accompanying_message:
        signals.append(
            CrossModalSignal(
                signal_type="missing_audio_context",
                severity="low",
                description=(
                    "The video has no audio track, so spoken confirmation of the accompanying "
                    "message could not be verified from the video itself."
                ),
                is_conclusive_proof=False,
            )
        )

    if accompanying_message and not visual_description:
        signals.append(
            CrossModalSignal(
                signal_type="visual_verification_limited",
                severity="low",
                description=(
                    "Visual scene observation was unavailable; accompanying claims rely "
                    "on text, audio, and external evidence."
                ),
                is_conclusive_proof=False,
            )
        )

    if combined_ocr and transcript.full_text:
        ocr_words = set(combined_ocr.lower().split())
        spoken_words = set(transcript.full_text.lower().split())
        overlap = len(ocr_words & spoken_words)
        if len(ocr_words) >= 8 and len(spoken_words) >= 8 and overlap == 0:
            signals.append(
                CrossModalSignal(
                    signal_type="subtitle_audio_divergence",
                    severity="medium",
                    description=(
                        "Embedded on-screen text and transcribed speech share almost no terms. "
                        "This is a signal to check for possible caption mismatch or dubbing — "
                        "not conclusive proof of manipulation."
                    ),
                    is_conclusive_proof=False,
                )
            )

    return signals


def analyze_video(
    video_path: Path,
    mime_type: str,
    work_dir: Path,
    accompanying_message: str = "",
) -> Tuple[
    MediaMetadata,
    OCRResult,
    VisualObservation,
    AudioTranscript,
    List[VideoTimelineEntry],
    List[CrossModalSignal],
]:
    """Run Stage 1-7 video pipeline: probe, frames, audio, transcript, OCR, timeline & cross-modal signals."""
    metadata = probe_video_metadata(video_path, mime_type)

    frames_dir = work_dir / "frames"
    raw_frames, frame_note = extract_video_frames(
        video_path=video_path,
        output_dir=frames_dir,
        duration_seconds=metadata.duration_seconds,
    )

    audio_path: Path | None = None
    if metadata.has_audio is not False:
        extracted_audio, _ = extract_audio_track(video_path, work_dir / "audio.wav")
        audio_path = extracted_audio

    transcript = audio_service.transcribe(audio_path, has_audio=metadata.has_audio)

    timeline: List[VideoTimelineEntry] = []
    ocr_blocks: List[str] = []
    visual_descriptions: List[str] = []
    observed_objects: List[str] = []
    observed_landmarks: List[str] = []
    vision_status = "unavailable"
    ocr_status = "unavailable"

    for f_info in raw_frames:
        f_path: Path = f_info["path"]
        f_ocr = ocr_service.extract_text(f_path)
        if f_ocr.status == "completed" and f_ocr.raw_text:
            ocr_status = "completed"
            ocr_blocks.append(f"[{f_info['timestamp_label']}] {f_ocr.raw_text}")
        elif f_ocr.status == "empty" and ocr_status == "unavailable":
            ocr_status = "empty"

        f_vis = vision_service.analyze_image(f_path, "image/jpeg")
        if f_vis.status == "completed":
            vision_status = "completed"
            if f_vis.observable_description:
                visual_descriptions.append(
                    f"[{f_info['timestamp_label']}] {f_vis.observable_description}"
                )
            observed_objects.extend(f_vis.objects)
            observed_landmarks.extend(f_vis.landmarks_or_setting)

        timeline.append(
            VideoTimelineEntry(
                timestamp_seconds=f_info["timestamp_seconds"],
                timestamp_label=f_info["timestamp_label"],
                frame_index=f_info["frame_index"],
                visual_description=f_vis.observable_description,
                ocr_text=f_ocr.raw_text,
                transcript_excerpt=_transcript_excerpt_for_ts(
                    transcript, f_info["timestamp_seconds"]
                ),
                relevant_claims=[],
                extraction_reason=f_info["extraction_reason"],
            )
        )

    # Note: work_dir (frames & audio) is cleaned up in the route's `finally:` block
    # after authenticity_assessment has finished inspecting sampled keyframes.

    combined_ocr_text = "\n".join(ocr_blocks)
    ocr_result = OCRResult(
        status=ocr_status if raw_frames else "unavailable",  # type: ignore[arg-type]
        provider="paddleocr",
        raw_text=combined_ocr_text,
        blocks=ocr_blocks,
        note=frame_note if not raw_frames else None,
    )

    visual_obs = VisualObservation(
        status=vision_status if raw_frames else "unavailable",  # type: ignore[arg-type]
        observable_description="\n".join(visual_descriptions),
        objects=list(dict.fromkeys(observed_objects))[:20],
        landmarks_or_setting=list(dict.fromkeys(observed_landmarks))[:10],
        limitations=frame_note if not raw_frames else "Observable details only; does not infer identity, intent, or emotional causes.",
    )

    signals = _detect_cross_modal_signals(
        accompanying_message=accompanying_message,
        transcript=transcript,
        combined_ocr=combined_ocr_text,
        visual_description=visual_obs.observable_description,
    )

    return metadata, ocr_result, visual_obs, transcript, timeline, signals
