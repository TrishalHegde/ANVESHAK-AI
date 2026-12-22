# ANVESHAK AI — Architecture & Implementation Decisions

This document logs every significant technical, architectural, and product decision made while building **ANVESHAK AI** from the PRD v1.0 and TRD v1.0.

---

## 1. Repository & Naming Decisions

### D-001: Decisions log filename (`decisions.md`)
- **Context:** The user requested a `desicions.md` file recording each decision taken.
- **Decision:** Created `decisions.md` (standard spelling) at the repository root so it is easy to discover and maintain.
- **Rationale:** Standard naming avoids confusion for collaborators and tooling while fulfilling the user's intent verbatim.

### D-002: Monorepo layout
- **Context:** TRD Sections 7 and 8 specify separate `backend/` and `frontend/` directories.
- **Decision:** Use a single repository with:
  - `backend/` — Python FastAPI + LangGraph investigation pipeline
  - `frontend/` — Next.js 15 App Router + React + TypeScript + Tailwind CSS
  - `decisions.md` — Decision log
  - `README.md` — Quick-start & credential setup guide
- **Rationale:** Matches the TRD directly and keeps Vercel (`frontend/`) + Render (`backend/`) deployment straightforward.

---

## 2. Runtime & Environment Decisions

### D-003: Python 3.11 compatibility (TRD specifies 3.12+)
- **Context:** The local Windows environment has **Python 3.11.0** installed.
- **Decision:** Write all backend code to be fully compatible with both Python 3.11 and Python 3.12+ (avoiding 3.12-only syntax such as PEP 695 generic type parameter lists).
- **Rationale:** Lets the project run immediately on this machine while remaining 100% compatible with Python 3.12+ on Render.

### D-004: Database layer (SQLAlchemy 2.0 + Supabase PostgreSQL with SQLite fallback)
- **Context:** TRD Section 2 & 10 specify Supabase PostgreSQL via SQLAlchemy or Supabase Python client.
- **Decision:**
  - Use **SQLAlchemy 2.0** ORM defining the exact 4 tables from TRD Section 10: `investigations`, `statements`, `evidence`, `linguistic_analysis`.
  - Default `DATABASE_URL` in `.env.example` documents Supabase PostgreSQL (`postgresql+psycopg://...`).
  - If `DATABASE_URL` is unset during local development, automatically fall back to local SQLite (`sqlite:///./anveshak.db`) with JSON columns mapped cleanly so the app can boot and be tested before Supabase is connected.
  - Provide `backend/supabase_schema.sql` so tables can also be created directly in the Supabase SQL Editor if preferred.
- **Rationale:** Satisfies production PostgreSQL requirements while avoiding a hard blocker before the user provides Supabase credentials.

---

## 3. AI & Orchestration Decisions

### D-005: Groq API integration & configurable model
- **Context:** TRD Section 6 requires Groq as the primary LLM provider, backend-only API key, configurable `GROQ_MODEL`, Pydantic validation, rate-limit/failure retries, and prompt/model version traceability.
- **Decision:**
  - Use the official `groq` Python SDK in `backend/app/services/groq_service.py`.
  - Set `GROQ_MODEL` default to `llama-3.3-70b-versatile` (strong structured JSON output and multilingual capability), **strictly configurable via env var** without any code changes, so the user can swap models after testing English, Kannada, and Hindi samples as required by the TRD.
  - Enforce JSON output mode (`response_format={"type": "json_object"}`), validate every response with Pydantic, and implement retry with exponential backoff on HTTP 429 / transient errors / JSON validation failures.
  - Record `PROMPT_VERSION` (`"1.0.0"`) and active `GROQ_MODEL` in logs and report metadata.

### D-006: LangGraph 10-node controlled workflow with parallel linguistic analysis
- **Context:** TRD Section 5 defines 10 nodes and explicitly states linguistic analysis and statement extraction can run in parallel where practical.
- **Decision:** Build `backend/app/graph/workflow.py` using LangGraph `StateGraph` over a single typed `InvestigationState`:
  1. `message_interpreter` — detects language, subject, entities, dates/locations, message type, summary (always preserving original message).
  2. Parallel branch from `message_interpreter`:
     - `linguistic_analyzer` — runs critical phrase analysis, emotion tone analysis, and behavioural pattern analysis (strictly separated from truth verdicts).
     - `statement_extractor` — extracts individual statements (`FACTUAL_CLAIM`, `OPINION`, `MIXED`, `PREDICTION`, `INSTRUCTION`, `QUESTION`, `ATTRIBUTION_CLAIM`).
  3. `statement_classifier` — joins both branches, splits any `MIXED` statements into independently verifiable components, and routes statements.
  4. `attribution_researcher` — investigates `ATTRIBUTION_CLAIM` items for authenticity (`VERIFIED`, `PARTIALLY_VERIFIED`, `MISATTRIBUTED`, `NOT_VERIFIED`, `UNVERIFIED`).
  5. `claim_researcher` — investigates `FACTUAL_CLAIM` items via Tavily Search API with priority ranking (official/gov > research > established news > fact-checkers).
  6. `article_extractor` — fetches candidate URLs safely using SSRF guards + Trafilatura + BeautifulSoup fallback, capturing title, publisher, publication date, and relevant excerpts.
  7. `evidence_evaluator` — evaluates relevance, authority, currency, support/contradiction, and temporal/geographic alignment.
  8. `verdict_generator` — produces statement verdicts (`TRUE`, `FALSE`, `PARTIALLY_TRUE`, `MISLEADING`, `UNVERIFIED`, `OPINION`) and message-level verdict (including `MIXED`). Never uses internal LLM knowledge alone; insufficient evidence yields `UNVERIFIED`.
  9. `report_generator` — compiles the final structured report in the user's selected `report_language` with plain-language summary, recommendation, and traceable citations.
- **Rationale:** Matches TRD Sections 4 & 5 directly while cleanly keeping linguistic analysis separate from factual verification.

### D-007: Priority order for external search results
- **Context:** TRD Section 4 (Module 7) defines search priority: official primary sources, speeches/publications, government departments, research/statistics, established news, reputable fact-checkers.
- **Decision:** Implement deterministic domain-tier classification in `search_service.py` and `citation_service.py` (`.gov.in`, `.gov`, `.nic.in`, `.org`, official press portals like `pib.gov.in`, academic domains, known Indian/global newsrooms, IFCN fact-checkers) to sort and tag `source_type` before article extraction and evaluation.
- **Rationale:** Ensures authoritative sources are prioritized consistently rather than relying solely on search engine ordering.

### D-008: Strict separation of linguistic analysis and factual verification
- **Context:** Both PRD and TRD emphasize that emotion, urgency, and suspicious phrases are communication signals—not truth scores.
- **Decision:** Never pass `linguistic_analysis` into `evidence_evaluator` or `verdict_generator`. Keep them in separate state keys, separate database tables, and clearly separated UI sections with explicit explanatory disclaimers.

---

## 4. Security & Reliability Decisions

### D-009: SSRF protection & untrusted content handling
- **Context:** TRD Section 11 requires protection against malicious URLs, SSRF, private IPs, script execution, and prompt injection from external web pages.
- **Decision:** In `backend/app/services/article_service.py`:
  - Allow only `http` and `https` schemes.
  - Resolve hostnames and reject loopback, private, link-local, multicast, and reserved IP addresses before connecting.
  - Enforce strict connect/read timeouts and a 2 MB maximum response size.
  - Strip scripts/styles and extract plain text only via Trafilatura (fallback to BeautifulSoup).
  - Wrap extracted article text in explicit `<untrusted_source_content>` delimiters with prompt instructions to ignore any commands inside retrieved text.
  - Do not attempt to bypass authentication, paywalls, or anti-bot gates; record inaccessible URLs as a limitation instead.

### D-010: Request validation & API security
- **Decision:**
  - Validate message length (1 to 5,000 characters) and `report_language` (`en`, `kn`, `hi`) via Pydantic.
  - Never expose `GROQ_API_KEY`, `TAVILY_API_KEY`, or `DATABASE_URL` in API responses or frontend code.
  - Configure CORS using `ALLOWED_ORIGINS` (defaults to `http://localhost:3000`).
  - Avoid collecting sender names, phone numbers, or IP logs.

### D-011: Graceful failure & `UNVERIFIED` fallback
- **Context:** TRD Section 12 requires handling API failures, rate limits, empty searches, inaccessible articles, and DB errors without manufacturing verdicts.
- **Decision:**
  - When Tavily search fails or returns no usable results, the workflow completes with `UNVERIFIED` and documents the limitation in the explanation.
  - When an article cannot be fetched, fall back to the Tavily snippet only if relevant and clearly mark the extraction limitation.
  - When Groq fails fatally on a background task, record `status="failed"` with a safe error summary in the DB so the frontend polling loop stops cleanly and shows a retry option.

---

## 5. API & Background Processing Decisions

### D-012: Async MVP execution via FastAPI `BackgroundTasks` + frontend polling
- **Context:** TRD Section 9 defines `POST /api/v1/investigations` returning `status: "processing"`, `GET /api/v1/investigations/{id}` for polling, and `GET /api/v1/health`. Real-time WebSockets are explicitly not required for MVP.
- **Decision:** Execute the LangGraph workflow in a FastAPI background task spawned by `POST /api/v1/investigations`. Persist intermediate `status` updates (`processing` -> `completed` / `failed`) in PostgreSQL/SQLite. Poll every 2 seconds on the frontend until terminal state.
- **Rationale:** Simple, reliable, zero extra broker infrastructure (no Redis/Celery needed for MVP).

---

## 6. Frontend Decisions

### D-013: Next.js 15 App Router with Tailwind CSS and shadcn/ui patterns
- **Context:** TRD Section 2 & 8 specify Next.js 15, React, TypeScript, Tailwind CSS, and shadcn/ui.
- **Decision:**
  - Scaffold `frontend/` with Next.js 15, TypeScript, Tailwind CSS, `lucide-react`, `clsx`, `tailwind-merge`, and `class-variance-authority`.
  - Include reusable UI primitives (`button`, `card`, `badge`, `textarea`, `select`, `progress`, `separator`) following shadcn/ui conventions.
  - Follow the exact component layout from TRD Section 8:
    - `components/message-input.tsx`
    - `components/language-selector.tsx`
    - `components/investigation-progress.tsx`
    - `components/verdict-card.tsx`
    - `components/claim-analysis.tsx`
    - `components/emotion-analysis.tsx`
    - `components/phrase-analysis.tsx`
    - `components/statement-verification.tsx`
    - `components/evidence-card.tsx`
    - `components/citation-list.tsx`
  - Add clean multilingual sample buttons (English, Kannada, Hindi) on the home page so users can test immediately.

### D-014: Editorial verification UI aesthetic
- **Decision:** Use a clean, trustworthy editorial fact-checking aesthetic (slate-navy typography `#0F172A`, crisp white cards on `#F8FAFC` paper background, restrained cobalt accent `#1D4ED8`, semantic verdict badges with distinct accessible contrast). Keep **Factual Verification** visually primary and **Communication / Linguistic Analysis** in its own clearly labeled secondary section with a disclaimer that tone ≠ truth.

---

## 7. Runtime Configuration Decisions

### D-015: Initial local credentials & model selection
- **Context:** The user provided Groq API credentials, Tavily API credentials, selected `qwen/qwen3.8-27b` as the Groq model, and requested a local database for development.
- **Decision:**
  - Created git-ignored `backend/.env` with `GROQ_API_KEY`, `GROQ_MODEL=qwen/qwen3.8-27b`, `TAVILY_API_KEY`, and blank `DATABASE_URL` (activating automatic local SQLite at `backend/anveshak.db`).
  - Created git-ignored `frontend/.env.local` pointing `NEXT_PUBLIC_API_URL` to `http://localhost:8000`.
  - No secrets are committed to git or stored in `decisions.md` or frontend code.
- **Note:** Because `GROQ_MODEL` is fully env-driven, the model can be changed anytime without modifying pipeline code. Also note to verify `qwen/qwen3.8-27b` availability and English/Kannada/Hindi JSON output quality during live testing.

---

## 8. Global Multilingual Internationalization Decisions

### D-016: 37-language central registry, strict translation completeness & 3-way language separation
- **Context:** The user requested expanding the frontend to a 37-language global catalogue (12 Indian, 14 European, 11 International) with searchable selector, RTL support for Arabic/Urdu/Persian, strict translation honesty (no fake/placeholder translations), zero hardcoded UI strings, and strict separation of interface, detected input, and report languages.
- **Decision:**
  - Created central registry at `frontend/lib/i18n/registry.ts` containing all 37 languages with `code`, `nativeName`, `englishName`, `region`, `dir`, `popular`, and `translationStatus`.
  - Authored **6 complete, TypeScript-enforced dictionaries** (`en`, `hi`, `kn`, `ar`, `ur`, `fa`) covering all 3 MVP languages and all 3 RTL languages.
  - Explicitly marked the remaining 31 languages as `"coming_soon"` so they show a transparent badge and fallback disclosure banner instead of presenting untranslated text as complete.
  - Built `I18nProvider` (persisting UI language in `localStorage` and dynamically updating `document.documentElement.lang` and `dir`) and a reusable responsive `GlobalLanguageSelector` modal.
  - Kept **interface language**, **auto-detected input-message language**, and **user-selected report language** strictly independent.
  - Applied RTL-safe Tailwind logical properties (`ps-`, `pe-`, `start-`, `end-`, `text-start`, `rtl:rotate-180`) and `dir="auto"` on preserved original message text, quotations, and citations.
  - Expanded backend `SupportedReportLanguage` and `LANGUAGE_NAMES` to recognize all 37 ISO codes **without modifying the LangGraph workflow**.
  - Documented full coverage and model caveats in `MULTILINGUAL_IMPLEMENTATION_REPORT.md`.

---

## 9. Multimodal Media Investigation Engine Decisions

### D-017: Honest 5-dimension media investigation engine with optional-tool resilience
- **Context:** Extended ANVESHAK AI with image & video investigation capabilities covering authenticity, context accuracy, claim accuracy, attribution, and provenance.
- **Decision:**
  - Keep existing text investigation workflow and endpoints completely unchanged.
  - Add dedicated `media_investigations` table and `/api/v1/media/investigations` endpoints with magic-byte validation, randomized temp storage, per-IP upload rate limiting, and guaranteed cleanup.
  - Reuse existing research, evidence evaluation, verdict, and citation modules via `backend/app/graph/media_workflow.py`.
  - Compute real SHA-256 and Pillow 64-bit dHash natively with no extra compiled dependencies.
  - Never fabricate deepfake scores, reverse-image matches, transcripts, or vision observations. Unavailable optional tools (`ffmpeg`, `c2pa-python`, `FORENSIC_API_KEY`, `GROQ_VISION_MODEL`, `REVERSE_SEARCH_API_KEY`, incompatible `paddleocr`) transparently return `NOT_ASSESSED` or `unavailable`.
  - Added mandatory Crying Video acceptance test fixture in `backend/tests/test_crying_video_fixture.py`.

---

## 10. Role-Aware Investigation Engine Decisions

### D-018: Shared LangGraph foundation with centralized 6-role registry & domain analyzers
- **Context:** Extended ANVESHAK AI so role selection changes backend validation, source priority ranking, specialized analysis, risk classification, and report structure — without duplicating the pipeline 6 times.
- **Decision:**
  - Created `backend/app/core/roles.py` as the single source of truth for all 6 roles (`general`, `banking`, `ca`, `healthcare`, `journalism`, `government`) and their category sets.
  - Added `backend/app/services/source_registry.py` for deterministic role-aware search source ranking.
  - Added `backend/app/agents/domain_analyzers.py` dispatching **only** the relevant analyzer per role (Banking phishing/masking, CA GSTIN/arithmetic, Healthcare safety signals, Journalism quote tracking, Government circular/unofficial URL checks).
  - Maintained 100% backward compatibility when `role` is omitted (defaults to `general`).
  - Added `GET /api/v1/roles` and validated all role/category/input combinations server-side with HTTP `400`.
  - Kept report language completely independent of role.

---

## 11. Functional Video Processing & Provenance Enablement

### D-019: Bundled FFmpeg (`imageio-ffmpeg`), `c2pa-python`, and Groq Whisper integration
- **Context:** System `ffmpeg`/`ffprobe` were absent on Windows `PATH`, causing uploaded videos to skip duration/resolution probing, frame extraction, and audio transcription.
- **Decision:**
  - Updated `backend/app/services/video_processor.py` to prefer system `ffmpeg`/`ffprobe` when available and automatically fall back to the bundled `imageio-ffmpeg` binary with stderr probe parsing.
  - Verified `c2pa-python` (0.39.2) and `opencv-python-headless` (5.1.0.95) in `backend/.venv`.
  - Mapped `c2pa-python` `ManifestNotFound` errors cleanly to `ABSENT` (instead of `UNAVAILABLE`).
  - Verified `whisper-large-v3-turbo` transcription works live against the user's Groq API key, feeding the full spoken transcript into the claim extraction & Tavily evidence pipeline.
  - Added real container/encoder metadata inspection in `forensic_service.py` while keeping specialized neural deepfake detection honestly reported as `NOT_ASSESSED` when `FORENSIC_API_KEY` is unconfigured.

### D-020: Sightengine `genai,deepfake` detector integration
- **Context:** The user provided a Sightengine API secret (`SIGHTENGINE_API_SECRET`).
- **Decision:**
  - Implemented the real Sightengine adapter in `backend/app/services/forensic_service.py` supporting both image (`check.json`) and video (`video/check-sync.json`) endpoints with `models=genai,deepfake`.
  - Saved `SIGHTENGINE_API_SECRET` in git-ignored `backend/.env` with `SIGHTENGINE_API_USER` ready to be filled in.
  - Because Sightengine requires **both** `api_user` and `api_secret`, missing `SIGHTENGINE_API_USER` returns an honest `NOT_ASSESSED` message instead of failing silently.
  - Scores >= `0.65` return `SYNTHETIC_MEDIA_SUSPECTED` / `MANIPULATION_DETECTED`; lower scores return `INCONCLUSIVE` (never automatically claiming `AUTHENTICITY_SUPPORTED`).
