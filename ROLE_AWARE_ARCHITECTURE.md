# ANVESHAK AI — Role-Aware Investigation Architecture

## 1. Design Principle

Role selection changes **what** ANVESHAK AI investigates and **how** it investigates it — not just UI labels. All 6 roles share one LangGraph foundation while resolving centralized role configuration, domain-specific source ranking, specialized deterministic analyzers, typed risk classifications, and structured report payloads.

## 2. Centralized Registries

- **Role & Category Registry:** `backend/app/core/roles.py`
  - Defines all 6 roles (`general`, `banking`, `ca`, `healthcare`, `journalism`, `government`), categories, allowed input types, extraction instructions, preferred sources, evidence criteria, and typed risk labels.
  - Exposes `GET /api/v1/roles` so the frontend stays synchronized while the backend remains the source of truth.
- **Domain Source Registry:** `backend/app/services/source_registry.py`
  - Deterministically ranks Tavily search results according to the active role's priority domains (`rbi.org.in`/`npci.org.in` for banking, `gst.gov.in`/`incometax.gov.in` for CA, `who.int`/`icmr.gov.in`/`pubmed` for healthcare, official news/primary sources for journalism, `.gov.in`/`pib.gov.in`/`egazette.gov.in` for government).

## 3. Specialized Analysis Modules

Implemented in `backend/app/agents/domain_analyzers.py`:
- **Banking:** Masks account/reference numbers, extracts URLs/amounts/dates/entities, flags phishing indicators (KYC threats, urgency, OTP/PIN/CVV, shortened/unofficial links), assigns `INFORMATIONAL` / `SUSPICIOUS` / `HIGH_RISK` / `CRITICAL`.
- **CA & Accounting:** Extracts GSTIN (format validation separate from authenticity), invoice/notice numbers, subtotal, CGST/SGST/IGST, and total; checks arithmetic consistency and intra+inter-state conflicts; assigns `NO_MAJOR_INCONSISTENCY_DETECTED` / `INCONSISTENCY_DETECTED` / `VERIFICATION_REQUIRED`.
- **Healthcare:** Flags absolute cure claims, treatment-stopping directives, and high-stakes disease references; assigns `LOW_CONCERN` / `UNCERTAIN` / `POTENTIALLY_HARMFUL` / `HIGH_CONCERN`. Never diagnoses or prescribes.
- **Journalism:** Detects attributed quotes, dates, and URLs; maps findings to `VERIFIED` / `INCOMPLETE` / `DISPUTED` / `MISLEADING`.
- **Government:** Extracts circular/notification numbers, detects unofficial URLs and fee requests; assigns `OFFICIALLY_VERIFIED` / `PARTIALLY_VERIFIED` / `UNVERIFIED` / `MISLEADING` / `MISATTRIBUTED`.
- **General:** Continues using the existing core investigation pipeline without overhead.
