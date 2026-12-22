from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Optional

from app.core.config import get_settings
from app.schemas.media import AudioTranscript, TranscriptSegment

logger = logging.getLogger(__name__)


class AudioService:
    """Configurable speech transcription service preserving original transcripts.

    Supports Groq Whisper API (`whisper-large-v3-turbo`) when GROQ_API_KEY is configured.
    Never fabricates transcripts when audio or transcription is unavailable.
    """

    def transcribe(
        self,
        audio_path: Optional[Path],
        has_audio: Optional[bool] = None,
    ) -> AudioTranscript:
        if has_audio is False or audio_path is None or not audio_path.exists():
            return AudioTranscript(
                status="no_audio" if has_audio is False else "unavailable",
                note=(
                    "Video has no audio track."
                    if has_audio is False
                    else "Audio track was not extracted (FFmpeg may be unavailable)."
                ),
            )

        settings = get_settings()
        if not settings.groq_configured:
            return AudioTranscript(
                status="unavailable",
                provider="groq-whisper",
                note="GROQ_API_KEY is not configured; speech transcription skipped.",
            )

        try:
            from groq import Groq

            client = Groq(api_key=settings.groq_api_key.strip(), timeout=60.0, max_retries=2)
            audio_bytes = audio_path.read_bytes()
            result = client.audio.transcriptions.create(
                file=(audio_path.name, audio_bytes),
                model=settings.groq_whisper_model,
                response_format="verbose_json",
            )

            full_text = getattr(result, "text", "") or ""
            language = getattr(result, "language", None)
            raw_segments = getattr(result, "segments", None) or []

            segments: List[TranscriptSegment] = []
            for seg in raw_segments:
                if isinstance(seg, dict):
                    start = float(seg.get("start", 0.0))
                    end = float(seg.get("end", start))
                    text = str(seg.get("text", "")).strip()
                else:
                    start = float(getattr(seg, "start", 0.0))
                    end = float(getattr(seg, "end", start))
                    text = str(getattr(seg, "text", "")).strip()
                if text:
                    segments.append(
                        TranscriptSegment(start_seconds=start, end_seconds=end, text=text)
                    )

            return AudioTranscript(
                status="completed",
                provider=settings.groq_whisper_model,
                language=language,
                full_text=full_text.strip(),
                segments=segments,
            )
        except Exception as exc:
            logger.warning("Audio transcription error: %s", exc)
            return AudioTranscript(
                status="error",
                provider=settings.groq_whisper_model,
                note=f"Speech transcription failed: {exc}",
            )


audio_service = AudioService()
