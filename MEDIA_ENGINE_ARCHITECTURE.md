# ANVESHAK AI — Multimodal Media Engine Architecture

This document describes the architecture of the Image and Video Misinformation Investigation Engine added to ANVESHAK AI while preserving 100% of the existing text investigation engine.

## 1. Three Distinct Investigation Dimensions

ANVESHAK AI never collapses media analysis into a single fake/real score. Every media report tracks five distinct, independent dimensions:

1. **Media Authenticity** (`AUTHENTICITY_SUPPORTED`, `MANIPULATION_DETECTED`, `SYNTHETIC_MEDIA_SUSPECTED`, `INCONCLUSIVE`, `NOT_ASSESSED`)
2. **Context Accuracy** (`SUPPORTED`, `MISLEADING`, `FALSE`, `UNVERIFIED`)
3. **Claim Accuracy** (`TRUE`, `FALSE`, `PARTIALLY_TRUE`, `MISLEADING`, `UNVERIFIED`, `OPINION`, `MIXED`)
4. **Attribution Accuracy** (when quotes/attributions are present)
5. **Provenance Status** (`VALID`, `INVALID`, `ABSENT`, `UNAVAILABLE`)

## 2. Backend Module Layout

```text
backend/app/
├── agents/
│   ├── image_analyzer.py             # Image metadata/hash, OCR, observable vision
│   ├── video_analyzer.py             # Probe, frames, audio, transcript, timeline, cross-modal signals
│   ├── media_authenticity_analyzer.py
│   ├── context_verifier.py           # Earlier appearance & context accuracy checks
│   └── provenance_analyzer.py        # EXIF + C2PA Content Credentials
├── services/
│   ├── media_service.py              # Magic-byte validation, randomized temp storage, SHA-256, dHash, EXIF
│   ├── video_processor.py            # Restricted FFmpeg/FFprobe subprocess wrapper
│   ├── audio_service.py              # Configurable Groq Whisper transcription
│   ├── ocr_service.py                # Lazy PaddleOCR wrapper (safe fallback)
│   ├── vision_service.py             # Configurable vision-capable LLM wrapper (observable facts only)
│   ├── reverse_search_service.py     # Honest earlier-appearance search (no fake reverse matches)
│   └── forensic_service.py           # C2PA & specialized detector hooks (honest NOT_ASSESSED)
├── schemas/
│   ├── media.py
│   ├── authenticity.py
│   └── context_report.py
├── graph/
│   └── media_workflow.py             # 4-stage LangGraph media workflow reusing existing claim pipeline
└── api/routes/
    └── media.py                      # Multipart upload + polling + timeline + evidence endpoints
```

## 3. API Endpoints

Existing text endpoints remain unchanged:
- `POST /api/v1/investigations`
- `GET /api/v1/investigations/{id}`
- `GET /api/v1/health`

New media endpoints:
- `POST /api/v1/media/investigations` — Multipart upload (`file`, `accompanying_message`, `report_language`, `expected_media_type`). Validates magic bytes, size limits, and per-IP rate limit.
- `GET /api/v1/media/investigations/{id}` — Full multidimensional report.
- `GET /api/v1/media/investigations/{id}/timeline` — Timestamped video timeline.
- `GET /api/v1/media/investigations/{id}/evidence` — Retrieved evidence citations.

## 4. Security & Privacy Controls

- **Magic-byte file signature validation** (`JPG`, `PNG`, `WEBP`, `MP4`, `MOV`, `WEBM`). Extensions are never trusted alone.
- **Configurable limits:** 15 MB max image, 100 MB max video, 300 s max duration, 12 max sampled frames, 90 s processing timeout, 10 uploads/min per IP.
- **Safe temporary storage:** Randomized filenames inside `backend/tmp_media`, path-traversal guards, automatic cleanup in `finally:` blocks after background processing completes.
- **Subprocess safety:** FFmpeg/FFprobe invoked with argument arrays (never `shell=True`) and hard timeouts.
