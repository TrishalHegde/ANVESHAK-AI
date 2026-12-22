# ANVESHAK AI — Multilingual Implementation Report

**Date:** 2026-12-22  
**Scope:** Global 37-language catalogue, central registry, complete dictionaries for 6 languages (3 primary MVP + all 3 RTL), full RTL layout support, independent 3-way language separation, searchable desktop/mobile selector, and zero hardcoded UI strings.

---

## 1. Architecture Summary

| Layer | File(s) | Purpose |
| --- | --- | --- |
| Central Language Registry | `frontend/lib/i18n/registry.ts` | Single source of truth for all 37 languages (`code`, `nativeName`, `englishName`, `region`, `dir`, `popular`, `translationStatus`). |
| Strict Dictionary Contract | `frontend/lib/i18n/types.ts` | TypeScript `TranslationDictionary` interface enforcing 100% key parity across every completed translation file. |
| Dictionary Loader | `frontend/lib/i18n/index.ts` | Maps completed dictionaries (`COMPLETE_DICTIONARIES`), exposes `hasCompleteTranslation()` and honest English fallback disclosure (`isFallback: true`). |
| Complete Dictionaries | `frontend/lib/i18n/dictionaries/{en,hi,kn,ar,ur,fa}.ts` | Full native translations for English, Hindi, Kannada, Arabic, Urdu, and Persian. |
| Context & Persistence | `frontend/components/i18n-provider.tsx` | Manages `uiLanguage`, persists to `localStorage` (`anveshak_ui_language`), and dynamically updates `document.documentElement.lang` and `dir`. |
| Searchable Global Selector | `frontend/components/global-language-selector.tsx` | Accessible modal/drawer for both desktop and mobile with search (native name, English name, ISO code), Popular section, Regional groups, RTL badges, completion badges, and current-selection indicator. |
| App Shell & Fallback Banner | `frontend/components/app-shell.tsx` | Header/footer localized via `useI18n()`. Shows an explicit amber notice when a user picks a `"coming_soon"` interface language. |
| Backend Catalogue Alignment | `backend/app/core/prompts.py`, `backend/app/schemas/message.py` | Expanded `LANGUAGE_NAMES` and `SupportedReportLanguage` to recognize all 37 ISO codes. **No changes made to the LangGraph workflow.** |

---

## 2. Independent 3-Way Language Separation

These three language contexts remain strictly independent:

1. **Interface Language (`uiLanguage`)** — Selected in the header's `GlobalLanguageSelector`, persisted in `localStorage`, controls UI labels and document `dir` (`ltr`/`rtl`). Can be changed at any time without losing or altering message/report choices.
2. **Detected Input-Message Language (`language` in API response)** — Automatically detected by the backend `message_interpreter` node from the submitted text regardless of the active interface language.
3. **Report Language (`reportLanguage`)** — Chosen independently via `LanguageSelector` inside `MessageInput` and sent in `POST /api/v1/investigations`.

Original submitted messages, quotations, article titles, and excerpts are **preserved verbatim** and wrapped in `dir="auto"` so bidirectional/mixed-script text renders cleanly inside both LTR and RTL layouts.

---

## 3. RTL Support (Arabic, Urdu, Persian)

Implemented and structurally verified for `ar`, `ur`, and `fa`:
- Dynamic `<html dir="rtl" lang="ar|ur|fa">` and wrapper `dir={dir}` updated immediately on language change.
- CSS logical properties throughout (`ps-`, `pe-`, `ms-`, `me-`, `start-`, `end-`, `text-start`) replacing physical left/right spacing.
- Directional icons (`ArrowRight`, `ArrowLeft`) flip automatically via `rtl:rotate-180`.
- Forms (`<textarea dir="auto">`), search inputs, progress bars, modal dialogs, headers, and responsive grids mirror cleanly.
- Technical identifiers (character counters, percentages, domain names, statement codes like `S1`, model metadata strings) retain `dir="ltr"` for legibility.

---

## 4. Complete Translation Coverage Matrix (37 Languages)

**Summary:**
- **Total Registered Languages:** 37 (12 Indian · 14 European · 11 Other International)
- **Complete UI Translations (`translationStatus: "complete"`):** **6** (`en`, `hi`, `kn`, `ar`, `ur`, `fa`)
- **Registered — UI Translation Pending (`translationStatus: "coming_soon"`):** **31**

### Indian Languages (12)

| Code | Native Name | English Name | Dir | Popular | UI Translation Status |
| --- | --- | --- | --- | --- | --- |
| `en` | English | English | LTR | Yes | **Complete** |
| `hi` | हिन्दी | Hindi | LTR | Yes | **Complete** |
| `kn` | ಕನ್ನಡ | Kannada | LTR | Yes | **Complete** |
| `ta` | தமிழ் | Tamil | LTR | Yes | Coming soon (honest EN fallback) |
| `te` | తెలుగు | Telugu | LTR | No | Coming soon (honest EN fallback) |
| `ml` | മലയാളം | Malayalam | LTR | No | Coming soon (honest EN fallback) |
| `mr` | मराठी | Marathi | LTR | No | Coming soon (honest EN fallback) |
| `bn` | বাংলা | Bengali | LTR | Yes | Coming soon (honest EN fallback) |
| `gu` | ગુજરાતી | Gujarati | LTR | No | Coming soon (honest EN fallback) |
| `pa` | ਪੰਜਾਬੀ | Punjabi | LTR | No | Coming soon (honest EN fallback) |
| `ur` | اردو | Urdu | **RTL** | Yes | **Complete** |
| `or` | ଓଡ଼ିଆ | Odia | LTR | No | Coming soon (honest EN fallback) |

### European Languages (14)

| Code | Native Name | English Name | Dir | Popular | UI Translation Status |
| --- | --- | --- | --- | --- | --- |
| `fr` | Français | French | LTR | Yes | Coming soon (honest EN fallback) |
| `de` | Deutsch | German | LTR | No | Coming soon (honest EN fallback) |
| `es` | Español | Spanish | LTR | Yes | Coming soon (honest EN fallback) |
| `pt` | Português | Portuguese | LTR | No | Coming soon (honest EN fallback) |
| `it` | Italiano | Italian | LTR | No | Coming soon (honest EN fallback) |
| `nl` | Nederlands | Dutch | LTR | No | Coming soon (honest EN fallback) |
| `ru` | Русский | Russian | LTR | No | Coming soon (honest EN fallback) |
| `uk` | Українська | Ukrainian | LTR | No | Coming soon (honest EN fallback) |
| `pl` | Polski | Polish | LTR | No | Coming soon (honest EN fallback) |
| `el` | Ελληνικά | Greek | LTR | No | Coming soon (honest EN fallback) |
| `sv` | Svenska | Swedish | LTR | No | Coming soon (honest EN fallback) |
| `no` | Norsk | Norwegian | LTR | No | Coming soon (honest EN fallback) |
| `da` | Dansk | Danish | LTR | No | Coming soon (honest EN fallback) |
| `fi` | Suomi | Finnish | LTR | No | Coming soon (honest EN fallback) |

### Other International Languages (11)

| Code | Native Name | English Name | Dir | Popular | UI Translation Status |
| --- | --- | --- | --- | --- | --- |
| `ar` | العربية | Arabic | **RTL** | Yes | **Complete** |
| `zh` | 中文 | Chinese | LTR | Yes | Coming soon (honest EN fallback) |
| `ja` | 日本語 | Japanese | LTR | No | Coming soon (honest EN fallback) |
| `ko` | 한국어 | Korean | LTR | No | Coming soon (honest EN fallback) |
| `tr` | Türkçe | Turkish | LTR | No | Coming soon (honest EN fallback) |
| `id` | Bahasa Indonesia | Indonesian | LTR | No | Coming soon (honest EN fallback) |
| `ms` | Bahasa Melayu | Malay | LTR | No | Coming soon (honest EN fallback) |
| `th` | ไทย | Thai | LTR | No | Coming soon (honest EN fallback) |
| `vi` | Tiếng Việt | Vietnamese | LTR | No | Coming soon (honest EN fallback) |
| `sw` | Kiswahili | Swahili | LTR | No | Coming soon (honest EN fallback) |
| `fa` | فارسی | Persian | **RTL** | No | **Complete** |

---

## 5. Model Compatibility Notice

- UI translation completeness is **independent** of Groq LLM capability.
- The backend accepts any of the 37 ISO codes for `report_language` and passes the language name in prompts without changing the LangGraph workflow.
- Per TRD Section 6, do **not** assume the active `GROQ_MODEL` (`qwen/qwen3.8-27b`) performs equally across all 37 languages. Low-resource Indian/international languages (e.g., Odia, Swahili, Malayalam, Thai) should be empirically evaluated for JSON validity, factual fidelity, and script accuracy before advertising full report support.

---

## 6. Verification Results

- **Backend Python syntax (`python -m compileall -q backend/app`):** Passed (`BACKEND_SYNTAX_OK`).
- **Frontend TypeScript (`npx tsc --noEmit`):** Passed with 0 errors (`TSC_OK`).
- **Frontend production build (`npm run build`):** Passed cleanly on Next.js 15.5.31 (after clearing stale `.next` cache):
  - `○ /` — 6.08 kB (134 kB First Load JS)
  - `○ /_not-found` — 995 B (104 kB First Load JS)
  - `ƒ /investigation/[id]` — 6.54 kB (138 kB First Load JS)
  - Shared JS — 103 kB
