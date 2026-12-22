from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


MediaType = Literal["image", "video"]
MatchType = Literal["exact_match", "visually_similar", "related_footage", "unverified_match"]


class MediaMetadata(BaseModel):
    media_type: MediaType
    mime_type: str
    file_size_bytes: int
    sha256_hash: str
    perceptual_hash: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    duration_seconds: Optional[float] = None
    frame_rate: Optional[float] = None
    has_audio: Optional[bool] = None
    exif_available: bool = False
    exif_summary: Dict[str, Any] = Field(default_factory=dict)
    metadata_note: Optional[str] = None


class OCRResult(BaseModel):
    status: Literal["completed", "unavailable", "empty", "error"] = "unavailable"
    provider: str = "paddleocr"
    raw_text: str = ""
    blocks: List[str] = Field(default_factory=list)
    note: Optional[str] = None


class VisualObservation(BaseModel):
    status: Literal["completed", "unavailable", "error"] = "unavailable"
    provider: Optional[str] = None
    observable_description: str = ""
    objects: List[str] = Field(default_factory=list)
    visible_text: List[str] = Field(default_factory=list)
    landmarks_or_setting: List[str] = Field(default_factory=list)
    limitations: Optional[str] = None


class TranscriptSegment(BaseModel):
    start_seconds: float
    end_seconds: float
    text: str
    speaker: Optional[str] = None


class AudioTranscript(BaseModel):
    status: Literal["completed", "no_audio", "unavailable", "error"] = "unavailable"
    provider: Optional[str] = None
    language: Optional[str] = None
    full_text: str = ""
    segments: List[TranscriptSegment] = Field(default_factory=list)
    note: Optional[str] = None


class VideoTimelineEntry(BaseModel):
    timestamp_seconds: float
    timestamp_label: str
    frame_index: int
    visual_description: str = ""
    ocr_text: str = ""
    transcript_excerpt: str = ""
    relevant_claims: List[str] = Field(default_factory=list)
    extraction_reason: str = "interval"


class CrossModalSignal(BaseModel):
    signal_type: str
    severity: Literal["low", "medium", "high"] = "low"
    description: str
    is_conclusive_proof: bool = False


class EarlierAppearance(BaseModel):
    title: str
    url: str
    publisher: Optional[str] = None
    publication_date: Optional[str] = None
    match_type: MatchType = "unverified_match"
    similarity_note: Optional[str] = None
    excerpt: Optional[str] = None
