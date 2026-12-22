# ANVESHAK AI — Media Engine Implementation Report

**Date:** 2026-12-22

## 1. Implemented Features (Honest Status)

| Feature | Status | Details |
| --- | --- | --- |
| 3-Mode Frontend UI (Text / Image / Video) | **Implemented** | Tabs on homepage using existing i18n system (`en`, `hi`, `kn`, `ar`, `ur`, `fa`). |
| Drag & drop media upload + preview | **Implemented** | Shows preview, filename, file size, video duration, accompanying message, report language selector. |
| Magic-byte file signature validation | **Implemented** | Validates JPEG, PNG, WEBP, MP4, MOV, WEBM; rejects spoofed headers/executables. |
| Randomized temp storage & cleanup | **Implemented** | Path-traversal guard + automatic cleanup after processing. |
| Upload rate limiting | **Implemented** | Per-IP 10 uploads/min configurable via `MEDIA_UPLOAD_RATE_LIMIT_PER_MINUTE`. |
| Image SHA-256 & Perceptual dHash | **Implemented** | Uses Python `hashlib` + Pillow 64-bit difference hash (no extra native deps). |
| Image EXIF inspection | **Implemented** | Extracts camera/software/date tags; explicitly notes missing metadata ≠ fake. |
| Media LangGraph workflow | **Implemented** | Reuses existing `message_interpreter`, `statement_extractor`, `research_agent`, `evidence_evaluator`, `verdict_generator`, `citation_service`. |
| Multidimensional Report UI | **Implemented** | Displays all 5 separate dimensions on `/media/[id]` with RTL support and zero hardcoded strings. |
| Mandatory Crying Video Acceptance Fixture | **Implemented** | Unit tests in `backend/tests/test_crying_video_fixture.py`. |

## 2. Optional / Environment-Dependent Integrations

These integrations are wired with real interfaces and honest fallback statuses (`UNAVAILABLE` / `NOT_ASSESSED`) — no scores, transcripts, or matches are ever fabricated:

| Integration | Env / System Requirement | Current Machine Status | Behavior When Unavailable |
| --- | --- | --- | --- |
| FFmpeg / FFprobe (video metadata, frames, audio) | `ffmpeg` & `ffprobe` on `PATH` | **Not installed** | Returns clear `metadata_note`; skips frame & audio extraction safely. |
| PaddleOCR | Compatible `numpy<2` + `protobuf<=3.20` | **ABI mismatch in global Python** | Safely catches error, returns `status: "unavailable"`. |
| Vision Scene Analysis | `GROQ_VISION_MODEL` in `backend/.env` | **Not configured** | Returns `status: "unavailable"` with config note. |
| Speech Transcription | `GROQ_API_KEY` + FFmpeg audio extraction | **Groq key set; FFmpeg absent** | Ready once FFmpeg is installed; uses `whisper-large-v3-turbo`. |
| C2PA Cryptographic Provenance | `pip install c2pa-python` | **Not installed** | Falls back to EXIF check & honest `UNAVAILABLE`/`ABSENT`. |
| Specialized Deepfake / AI Detector | `FORENSIC_API_KEY` | **Not configured** | Returns `NOT_ASSESSED` (never auto-returns `AUTHENTICITY_SUPPORTED`). |
| Pixel-Level Reverse-Image Search | `REVERSE_SEARCH_API_KEY` | **Not configured** | Uses Tavily text/context clues tagged `unverified_match`. |
