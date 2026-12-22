# ANVESHAK AI — Role-Aware Implementation Report

**Date:** 2026-12-22

## Summary of Changes

1. **Centralized Role Registry (`backend/app/core/roles.py`)** — 6 roles and full category sets exactly matching the specification.
2. **Domain Source Registry (`backend/app/services/source_registry.py`)** — Deterministic role-aware ranking integrated directly into `search_service.py`.
3. **Specialized Domain Analyzers (`backend/app/agents/domain_analyzers.py`)** — Genuine structured extractors and risk classifiers for Banking, CA, Healthcare, Journalism, and Government.
4. **Backward-Compatible API & Validation (`backend/app/api/routes/investigation.py`)** —
   - Added `GET /api/v1/roles`.
   - Extended `POST /api/v1/investigations` with optional `role` and `category`.
   - Invalid role, mismatched role/category, or unsupported input type returns HTTP `400`.
   - Missing `role` defaults to `general` for full backward compatibility.
5. **Database Extensions (`backend/app/database/models.py`)** — Added `role`, `category`, `report_schema_version`, `risk_classification`, and `domain_analysis` columns on `Investigation` without breaking existing records.
6. **LangGraph Workflow (`backend/app/graph/`)** — Carries role & category in state, passes role to search ranking, and dispatches **only** the relevant specialized analyzer.
7. **Frontend Integration** — Role & category selectors added to `MessageInput`, and domain-specific analysis + risk classification rendered on `/investigation/[id]`.

## Known Limitations

- Live government GST/Income Tax portal API verification is not connected; CA analysis clearly distinguishes GSTIN format validity and arithmetic checks from live registry authenticity.
- Domain analysis uses deterministic checks plus the existing LLM/evidence pipeline; it never fabricates external verification or numerical confidence scores.
