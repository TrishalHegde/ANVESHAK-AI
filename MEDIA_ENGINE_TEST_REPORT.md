# ANVESHAK AI — Media Engine Test Report

**Date:** 2026-12-22

## 1. Automated Verification Summary

- **Backend Python syntax (`python -m compileall -q backend/app`):** Passed (`BACKEND_SYNTAX_OK`).
- **Media security & crying-video fixture tests (`python -m unittest backend/tests/test_crying_video_fixture.py -v`):** Passed **7/7 tests** in `0.020s`.
- **Frontend TypeScript (`npx tsc --noEmit`):** Passed with 0 errors (`TSC_OK`).
- **Frontend production build (`npm run build`):** Passed cleanly on Next.js 15.5.31:
  - `○ /` — 8.03 kB (139 kB First Load JS)
  - `○ /_not-found` — 995 B (104 kB First Load JS)
  - `ƒ /investigation/[id]` — 4.68 kB (143 kB First Load JS)
  - `ƒ /media/[id]` — 3.67 kB (142 kB First Load JS)
  - Shared JS — 103 kB

## 2. Covered Test Cases

1. Valid magic-byte detection for JPEG, PNG, WEBP, MP4, MOV, and WEBM.
2. Rejection of spoofed extensions / PE executable bytes.
3. Rejection of image/video type mismatch against expected mode.
4. Honest authenticity reporting: missing detector returns `NOT_ASSESSED` and never `AUTHENTICITY_SUPPORTED`.
5. Crying Video fixture without earlier source → `context_accuracy == "UNVERIFIED"` (never forced to `MISLEADING`).
6. Crying Video fixture with earlier unrelated publication → `context_accuracy == "MISLEADING"`, with 4 distinct extracted claims.
