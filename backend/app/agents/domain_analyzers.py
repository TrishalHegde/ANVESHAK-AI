from __future__ import annotations

import re
from typing import Any, Dict, List
from urllib.parse import urlparse

from app.core.roles import RoleId

# ---- Shared Extraction Helpers ----
_URL_RE = re.compile(r"https?://[^\s<>'\"`]+", re.IGNORECASE)
_AMOUNT_RE = re.compile(r"(?:rs\.?|inr|₹|\$)\s?[\d,]+(?:\.\d{1,2})?", re.IGNORECASE)
_DATE_RE = re.compile(
    r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2}|\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})\b",
    re.IGNORECASE,
)
_GSTIN_RE = re.compile(r"\b\d{2}[A-Z]{5}\d{4}[A-Z][1-9A-Z]Z[0-9A-Z]\b")
_LONG_DIGITS_RE = re.compile(r"\b\d{9,18}\b")
_SHORTENER_HOSTS = {"bit.ly", "tinyurl.com", "t.co", "rb.gy", "is.gd", "cutt.ly", "shorturl.at"}


def _mask_sensitive_digits(text: str) -> List[str]:
    """Extract account/reference-like numbers while masking sensitive middle digits."""
    masked: List[str] = []
    for match in _LONG_DIGITS_RE.findall(text):
        masked.append(f"{'*' * (len(match) - 4)}{match[-4:]}")
    return list(dict.fromkeys(masked))


# ---- 1. Banking & Financial Services Analyzer ----
def run_banking_analysis(message: str, category: str) -> Dict[str, Any]:
    lower = message.lower()
    urls = _URL_RE.findall(message)
    amounts = _AMOUNT_RE.findall(message)
    dates = _DATE_RE.findall(message)
    masked_refs = _mask_sensitive_digits(message)

    phishing_indicators: List[str] = []
    if any(k in lower for k in ("account will be blocked", "account suspended", "blocked today", "frozen")):
        phishing_indicators.append("Account-blocking or suspension threat")
    if any(k in lower for k in ("kyc", "update kyc", "verify kyc", "re-kyc")):
        phishing_indicators.append("KYC verification request")
    if any(k in lower for k in ("immediately", "urgent", "within 24 hours", "midnight", "expire")):
        phishing_indicators.append("Artificial urgency deadline")
    if any(k in lower for k in ("otp", "pin", "cvv", "password", "passcode")):
        phishing_indicators.append("Sensitive credential request (OTP/PIN/CVV)")
    if any(k in lower for k in ("click here", "click the link", "verify now", "login here")):
        phishing_indicators.append("Action-forcing link prompt")

    suspicious_urls: List[str] = []
    for u in urls:
        host = (urlparse(u).hostname or "").lower()
        if host in _SHORTENER_HOSTS or host.startswith("www.") and host[4:] in _SHORTENER_HOSTS:
            suspicious_urls.append(f"{u} (URL shortener hides destination)")
        elif not any(host.endswith(safe) for safe in ("rbi.org.in", "npci.org.in", "sebi.gov.in", "sbi.co.in", "hdfcbank.com", "icicibank.com")):
            suspicious_urls.append(f"{u} (unverified non-official domain)")

    claimed_entities: List[str] = []
    for entity in ("RBI", "Reserve Bank of India", "NPCI", "SBI", "HDFC", "ICICI", "Axis Bank", "SEBI", "UPI"):
        if entity.lower() in lower:
            claimed_entities.append(entity)

    # Deterministic domain-specific risk classification
    if "Sensitive credential request (OTP/PIN/CVV)" in phishing_indicators or (
        len(phishing_indicators) >= 2 and suspicious_urls
    ):
        risk = "CRITICAL"
    elif len(phishing_indicators) >= 2 or suspicious_urls:
        risk = "HIGH_RISK"
    elif len(phishing_indicators) == 1:
        risk = "SUSPICIOUS"
    else:
        risk = "INFORMATIONAL"

    limitations = [
        "Cannot confirm actual bank account compromise without authorized bank system logs.",
        "Payment screenshots alone never confirm successful settlement.",
    ]

    return {
        "domain": "banking",
        "category": category,
        "risk_classification": risk,
        "extracted_fields": {
            "claimed_entities": claimed_entities,
            "masked_account_or_txn_refs": masked_refs,
            "amounts": amounts,
            "dates": dates,
            "urls": urls,
            "kyc_requested": any("kyc" in p.lower() for p in phishing_indicators),
        },
        "phishing_indicators": phishing_indicators,
        "suspicious_urls": suspicious_urls,
        "limitations": limitations,
        "recommended_next_steps": [
            "Do not click links or share OTP/PIN/CVV from this message.",
            "Verify directly via the bank's official mobile app, website, or printed customer-care number.",
            "Report suspected financial fraud at cybercrime.gov.in or helpline 1930 (India).",
        ],
    }


# ---- 2. CA & Accounting Analyzer ----
def _extract_labeled_number(text: str, patterns: List[str]) -> float | None:
    for pat in patterns:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            raw = m.group(1).replace(",", "").strip()
            try:
                return float(raw)
            except ValueError:
                pass
    return None


def run_ca_analysis(message: str, category: str) -> Dict[str, Any]:
    gstins = list(dict.fromkeys(_GSTIN_RE.findall(message.upper())))
    dates = _DATE_RE.findall(message)

    inv_match = re.search(r"(?:invoice|inv|bill|notice)\s*(?:no\.?|number|#|:)\s*([A-Z0-9/-]{3,32})", message, re.IGNORECASE)
    invoice_number = inv_match.group(1) if inv_match else None

    subtotal = _extract_labeled_number(
        message,
        [r"(?:subtotal|sub-total|taxable\s*(?:value|amount))\s*[:=-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d{1,2})?)"],
    )
    cgst = _extract_labeled_number(
        message, [r"cgst(?:\s*@?\s*\d+%)?\s*[:=-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d{1,2})?)"]
    )
    sgst = _extract_labeled_number(
        message, [r"sgst(?:\s*@?\s*\d+%)?\s*[:=-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d{1,2})?)"]
    )
    igst = _extract_labeled_number(
        message, [r"igst(?:\s*@?\s*\d+%)?\s*[:=-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d{1,2})?)"]
    )
    total = _extract_labeled_number(
        message, [r"(?:grand\s*total|total\s*amount|total)\s*[:=-]?\s*(?:rs\.?|inr|₹)?\s*([\d,]+(?:\.\d{1,2})?)"]
    )

    inconsistencies: List[str] = []
    arithmetic_checked = False
    expected_total: float | None = None

    if subtotal is not None and total is not None:
        tax_sum = (cgst or 0.0) + (sgst or 0.0) + (igst or 0.0)
        if cgst is not None or sgst is not None or igst is not None:
            arithmetic_checked = True
            expected_total = round(subtotal + tax_sum, 2)
            diff = round(abs(expected_total - total), 2)
            if diff > 1.0:
                inconsistencies.append(
                    f"Arithmetic mismatch: subtotal ({subtotal}) + taxes ({round(tax_sum, 2)}) "
                    f"= {expected_total}, but stated total is {total} (difference: {diff})."
                )
        if (cgst or 0.0) > 0 and (sgst or 0.0) > 0 and (igst or 0.0) > 0:
            inconsistencies.append(
                "Both intra-state taxes (CGST/SGST) and inter-state tax (IGST) are charged simultaneously."
            )

    if inconsistencies:
        risk = "INCONSISTENCY_DETECTED"
    elif gstins or invoice_number or subtotal is not None:
        risk = "VERIFICATION_REQUIRED"
    else:
        risk = "VERIFICATION_REQUIRED"

    return {
        "domain": "ca",
        "category": category,
        "risk_classification": risk,
        "extracted_fields": {
            "gstins": gstins,
            "gstin_format_valid": bool(gstins),
            "invoice_or_notice_number": invoice_number,
            "dates": dates,
            "subtotal_taxable_value": subtotal,
            "cgst": cgst,
            "sgst": sgst,
            "igst": igst,
            "stated_total": total,
            "expected_total": expected_total,
        },
        "arithmetic_checked": arithmetic_checked,
        "inconsistencies": inconsistencies,
        "limitations": [
            "GSTIN format validity does NOT prove the registration is active or authentic.",
            "Live government GST/Income Tax portal record lookup is not connected; verify on gst.gov.in / incometax.gov.in.",
        ],
        "recommended_next_steps": [
            "Cross-check the GSTIN and invoice/notice reference directly on the official GST or Income Tax portal.",
            "Reconcile line-item tax rates and totals before approving payment or filing responses.",
        ],
    }


# ---- 3. Healthcare Professionals Analyzer ----
def run_healthcare_analysis(message: str, category: str) -> Dict[str, Any]:
    lower = message.lower()

    harm_signals: List[str] = []
    if any(k in lower for k in ("cures every", "cures all", "100% cure", "guaranteed cure", "completely cures")):
        harm_signals.append("Absolute/miracle cure claim without clinical qualification")
    if any(k in lower for k in ("stop taking", "replace your medicine", "no need for doctor", "avoid chemo")):
        harm_signals.append("Encourages stopping or replacing evidence-based medical care")
    if any(k in lower for k in ("cancer", "diabetes", "heart attack", "stroke", "hiv", "tuberculosis")):
        harm_signals.append("References high-stakes serious medical condition")

    study_mentioned = any(k in lower for k in ("study", "trial", "lancet", "nature", "pubmed", "icmr", "who", "journal"))

    if len(harm_signals) >= 2:
        risk = "HIGH_CONCERN"
    elif harm_signals:
        risk = "POTENTIALLY_HARMFUL"
    elif study_mentioned:
        risk = "UNCERTAIN"
    else:
        risk = "UNCERTAIN"

    return {
        "domain": "healthcare",
        "category": category,
        "risk_classification": risk,
        "extracted_fields": {
            "absolute_cure_claim": any("miracle" in s.lower() or "absolute" in s.lower() for s in harm_signals),
            "advises_stopping_treatment": any("stopping" in s.lower() for s in harm_signals),
            "references_study_or_body": study_mentioned,
        },
        "clinical_safety_signals": harm_signals,
        "limitations": [
            "ANVESHAK AI does not provide medical diagnosis, prescriptions, or treatment advice.",
            "Claims involving serious diseases require evaluation against peer-reviewed evidence (PubMed/WHO/ICMR/MoHFW).",
        ],
        "recommended_next_steps": [
            "Verify against official guidance from WHO, ICMR, MoHFW, or peer-reviewed clinical studies.",
            "Advise readers not to alter prescribed treatment without consulting a qualified clinician.",
        ],
    }


# ---- 4. Journalism & Media Analyzer ----
def run_journalism_analysis(message: str, category: str, overall_verdict: str) -> Dict[str, Any]:
    dates = _DATE_RE.findall(message)
    urls = _URL_RE.findall(message)
    has_quote = any(ch in message for ch in ('"', "“", "”", "'")) or any(
        k in message.lower() for k in ("said that", "stated that", "claimed that", "announced that")
    )

    risk_map = {
        "TRUE": "VERIFIED",
        "FALSE": "DISPUTED",
        "MISLEADING": "MISLEADING",
        "PARTIALLY_TRUE": "INCOMPLETE",
        "MIXED": "DISPUTED",
        "UNVERIFIED": "INCOMPLETE",
    }
    risk = risk_map.get(overall_verdict, "INCOMPLETE")

    return {
        "domain": "journalism",
        "category": category,
        "risk_classification": risk,
        "extracted_fields": {
            "contains_attributed_quote": has_quote,
            "dates_referenced": dates,
            "urls_referenced": urls,
        },
        "limitations": [
            "Attribution marked NOT_VERIFIED does not prove a quote was never spoken.",
            "Verify primary transcripts, parliamentary records, or original media publications before publishing.",
        ],
        "recommended_next_steps": [
            "Trace quotations to the original speech, interview, or official release.",
            "Check publication date and context before citing or republishing.",
        ],
    }


# ---- 5. Government & Public Services Analyzer ----
def run_government_analysis(message: str, category: str, overall_verdict: str) -> Dict[str, Any]:
    lower = message.lower()
    urls = _URL_RE.findall(message)
    dates = _DATE_RE.findall(message)
    ref_match = re.search(
        r"(?:circular|notification|order|advt|advertisement|ref)\s*(?:no\.?|number|#|:)\s*([A-Z0-9/().-]{3,40})",
        message,
        re.IGNORECASE,
    )
    circular_no = ref_match.group(1) if ref_match else None

    unofficial_urls = [
        u
        for u in urls
        if not any(
            (urlparse(u).hostname or "").lower().endswith(d)
            for d in (".gov.in", ".nic.in", ".gov", ".ac.in")
        )
    ]

    fee_requested = any(k in lower for k in ("pay fee", "registration fee", "application fee", "deposit"))

    if unofficial_urls and fee_requested:
        risk = "MISLEADING"
    elif overall_verdict == "TRUE":
        risk = "OFFICIALLY_VERIFIED"
    elif overall_verdict == "PARTIALLY_TRUE":
        risk = "PARTIALLY_VERIFIED"
    elif overall_verdict == "FALSE":
        risk = "MISATTRIBUTED"
    elif overall_verdict == "MISLEADING":
        risk = "MISLEADING"
    else:
        risk = "UNVERIFIED"

    return {
        "domain": "government",
        "category": category,
        "risk_classification": risk,
        "extracted_fields": {
            "circular_or_notification_number": circular_no,
            "dates_referenced": dates,
            "urls": urls,
            "unofficial_urls": unofficial_urls,
            "fee_requested": fee_requested,
        },
        "limitations": [
            "Only official .gov.in / .nic.in portals and PIB/Gazette releases confirm government authenticity.",
            "Unofficial URLs resembling government names must be treated as unverified.",
        ],
        "recommended_next_steps": [
            "Confirm the notification number directly on the relevant ministry/department portal or pib.gov.in.",
            "Never pay recruitment/scheme fees through links received on messaging apps.",
        ],
    }


def run_domain_analysis(
    *,
    role_id: RoleId,
    category: str,
    message: str,
    overall_verdict: str = "UNVERIFIED",
) -> Dict[str, Any] | None:
    """Dispatch only the specialized analyzer relevant to the selected role."""
    if role_id == "banking":
        return run_banking_analysis(message, category)
    if role_id == "ca":
        return run_ca_analysis(message, category)
    if role_id == "healthcare":
        return run_healthcare_analysis(message, category)
    if role_id == "journalism":
        return run_journalism_analysis(message, category, overall_verdict)
    if role_id == "government":
        return run_government_analysis(message, category, overall_verdict)
    return None
