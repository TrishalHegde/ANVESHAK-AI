from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional

RoleId = Literal["general", "banking", "ca", "healthcare", "journalism", "government"]


@dataclass(frozen=True)
class RoleConfig:
    id: RoleId
    display_name: str
    description: str
    categories: List[str]
    default_category: str
    supported_input_types: List[str]
    claim_extraction_instructions: str
    specialized_modules: List[str]
    preferred_sources: List[str]
    evidence_evaluation_criteria: List[str]
    risk_labels: List[str]
    report_schema_version: str = "1.0"
    priority_domains: List[str] = field(default_factory=list)


ROLE_REGISTRY: Dict[RoleId, RoleConfig] = {
    "general": RoleConfig(
        id="general",
        display_name="General Public",
        description="Everyday fact-checking for forwarded WhatsApp messages, viral claims, scams, and media.",
        categories=[
            "suspicious_message",
            "viral_news",
            "social_media_claim",
            "image_context",
            "video_context",
            "government_announcement",
            "online_scam",
            "investment_fraud",
        ],
        default_category="suspicious_message",
        supported_input_types=["text", "image", "video"],
        claim_extraction_instructions=(
            "Extract atomic factual claims, attributed statements, and opinions clearly."
        ),
        specialized_modules=[],
        preferred_sources=[
            "Official primary sources",
            "Government press releases",
            "Established news organizations",
            "Reputable fact-checking organizations",
        ],
        evidence_evaluation_criteria=[
            "Source relevance and authority",
            "Publication date and currency",
            "Direct support vs contradiction",
        ],
        risk_labels=["LOW", "MODERATE", "HIGH", "UNVERIFIED"],
        priority_domains=[
            "pib.gov.in",
            ".gov.in",
            ".gov",
            "reuters.com",
            "apnews.com",
            "bbc.com",
            "thehindu.com",
            "altnews.in",
            "boomlive.in",
            "factly.in",
        ],
    ),
    "banking": RoleConfig(
        id="banking",
        display_name="Banking and Financial Services",
        description="Investigate phishing alerts, fake KYC notices, RBI circulars, payment screenshots, and bank impersonation.",
        categories=[
            "phishing_message",
            "fake_bank_communication",
            "fake_rbi_circular",
            "fake_kyc_notice",
            "payment_screenshot",
            "suspicious_transaction_instruction",
            "investment_scam",
            "financial_document",
            "bank_impersonation",
        ],
        default_category="phishing_message",
        supported_input_types=["text", "image", "video"],
        claim_extraction_instructions=(
            "Extract claimed bank/regulator identity, KYC/blocking threats, account or transaction "
            "references (mask sensitive digits), URLs, amounts, deadlines, and payment instructions."
        ),
        specialized_modules=["banking_analysis"],
        preferred_sources=[
            "Reserve Bank of India (rbi.org.in)",
            "NPCI (npci.org.in)",
            "Official bank websites",
            "Government cybercrime advisories (cybercrime.gov.in)",
            "SEBI (sebi.gov.in)",
        ],
        evidence_evaluation_criteria=[
            "Matches official RBI/NPCI/bank domain",
            "Presence of phishing/impersonation indicators",
            "Never treat a screenshot alone as payment confirmation",
            "Never declare an account compromised without authorized evidence",
        ],
        risk_labels=["INFORMATIONAL", "SUSPICIOUS", "HIGH_RISK", "CRITICAL"],
        priority_domains=[
            "rbi.org.in",
            "npci.org.in",
            "sebi.gov.in",
            "cybercrime.gov.in",
            "sbi.co.in",
            "hdfcbank.com",
            "icicibank.com",
            "axisbank.com",
            "pib.gov.in",
            ".gov.in",
        ],
    ),
    "ca": RoleConfig(
        id="ca",
        display_name="CA and Accounting",
        description="Validate GST notices, invoices, income tax circulars, financial totals, and arithmetic consistency.",
        categories=[
            "gst_notice",
            "gst_invoice",
            "income_tax_notice",
            "tax_circular",
            "financial_statement",
            "bank_statement",
            "suspicious_invoice",
            "accounting_claim",
        ],
        default_category="gst_invoice",
        supported_input_types=["text", "image"],
        claim_extraction_instructions=(
            "Extract GSTIN, invoice numbers, taxable value, CGST/SGST/IGST amounts, total amount, "
            "dates, tax period, issuing organization, and notice references."
        ),
        specialized_modules=["ca_analysis"],
        preferred_sources=[
            "GST Portal (gst.gov.in)",
            "CBIC (cbic.gov.in)",
            "Income Tax Department (incometax.gov.in)",
            "Ministry of Finance (finmin.nic.in)",
            "ICAI (icai.org)",
        ],
        evidence_evaluation_criteria=[
            "Format validity of GSTIN and identifiers (separate from authenticity)",
            "Arithmetic consistency of subtotal, taxes, and grand total",
            "Alignment with official GST/Income Tax notifications",
        ],
        risk_labels=[
            "NO_MAJOR_INCONSISTENCY_DETECTED",
            "INCONSISTENCY_DETECTED",
            "VERIFICATION_REQUIRED",
        ],
        priority_domains=[
            "gst.gov.in",
            "cbic.gov.in",
            "incometax.gov.in",
            "finmin.nic.in",
            "icai.org",
            "pib.gov.in",
            ".gov.in",
            ".nic.in",
        ],
    ),
    "healthcare": RoleConfig(
        id="healthcare",
        display_name="Healthcare Professionals",
        description="Evaluate medical, drug, vaccine, treatment, and clinical research claims against authoritative health guidance.",
        categories=[
            "medical_claim",
            "drug_claim",
            "vaccine_claim",
            "disease_claim",
            "medical_advisory",
            "clinical_research",
            "medical_document",
            "treatment_claim",
        ],
        default_category="medical_claim",
        supported_input_types=["text", "image", "video"],
        claim_extraction_instructions=(
            "Extract medical claims, drug/remedy names, diseases, dosages, absolute cure claims, "
            "study references, outcomes, and target population."
        ),
        specialized_modules=["healthcare_analysis"],
        preferred_sources=[
            "World Health Organization (who.int)",
            "ICMR (icmr.gov.in)",
            "Ministry of Health and Family Welfare (mohfw.gov.in)",
            "PubMed (pubmed.ncbi.nlm.nih.gov)",
            "Peer-reviewed journals (The Lancet, Nature, NEJM)",
        ],
        evidence_evaluation_criteria=[
            "Study design and peer-review status",
            "Clinical guideline alignment",
            "Safety/harm potential of unproven cure claims",
            "Never provide diagnoses or treatment instructions",
        ],
        risk_labels=["LOW_CONCERN", "UNCERTAIN", "POTENTIALLY_HARMFUL", "HIGH_CONCERN"],
        priority_domains=[
            "who.int",
            "icmr.gov.in",
            "mohfw.gov.in",
            "pubmed.ncbi.nlm.nih.gov",
            "nih.gov",
            "cdc.gov",
            "thelancet.com",
            "nature.com",
            "nejm.org",
            "cochranelibrary.com",
        ],
    ),
    "journalism": RoleConfig(
        id="journalism",
        display_name="Journalism and Media",
        description="Verify news claims, attributed quotes, source provenance, misleading headlines, and media context.",
        categories=[
            "news_verification",
            "quote_verification",
            "image_context",
            "video_context",
            "deepfake_investigation",
            "source_verification",
            "headline_verification",
            "media_provenance",
        ],
        default_category="news_verification",
        supported_input_types=["text", "image", "video"],
        claim_extraction_instructions=(
            "Separate verifiable factual claims, attributed quotations (with speaker & date), "
            "publication references, and headline framing."
        ),
        specialized_modules=["journalism_analysis"],
        preferred_sources=[
            "Original primary publications and speeches",
            "Official statements and parliamentary records",
            "Established news wires (Reuters, AP, BBC)",
            "Reputable IFCN fact-checking organizations",
        ],
        evidence_evaluation_criteria=[
            "Primary source traceability",
            "Exact quotation wording and context comparison",
            "Publication date and media reuse verification",
        ],
        risk_labels=["VERIFIED", "INCOMPLETE", "DISPUTED", "MISLEADING"],
        priority_domains=[
            "reuters.com",
            "apnews.com",
            "bbc.com",
            "thehindu.com",
            "indianexpress.com",
            "sansad.in",
            "pib.gov.in",
            "altnews.in",
            "boomlive.in",
            "factcheck.org",
            "snopes.com",
        ],
    ),
    "government": RoleConfig(
        id="government",
        display_name="Government and Public Services",
        description="Verify government circulars, welfare schemes, recruitment notices, exams, and official impersonation.",
        categories=[
            "government_circular",
            "welfare_scheme",
            "recruitment_notice",
            "examination_notification",
            "public_advisory",
            "official_impersonation",
            "government_document",
        ],
        default_category="government_circular",
        supported_input_types=["text", "image", "video"],
        claim_extraction_instructions=(
            "Extract claimed department/ministry, circular or notification number, dates, "
            "scheme name, eligibility, application fee/deadline, and claimed official URLs."
        ),
        specialized_modules=["government_analysis"],
        preferred_sources=[
            "Official government portals (.gov.in, .nic.in)",
            "Press Information Bureau (pib.gov.in)",
            "Gazette of India (egazette.gov.in)",
            "Official department recruitment/exam portals",
        ],
        evidence_evaluation_criteria=[
            "Verification on genuine official government portal",
            "Circular/notification reference match",
            "Detection of unofficial application URLs or fee scams",
        ],
        risk_labels=[
            "OFFICIALLY_VERIFIED",
            "PARTIALLY_VERIFIED",
            "UNVERIFIED",
            "MISLEADING",
            "MISATTRIBUTED",
        ],
        priority_domains=[
            "pib.gov.in",
            "egazette.gov.in",
            "india.gov.in",
            "upsc.gov.in",
            "ssc.gov.in",
            "nta.ac.in",
            ".gov.in",
            ".nic.in",
            ".gov",
        ],
    ),
}


def resolve_role(role_id: Optional[str]) -> RoleConfig:
    """Resolve a role ID safely, defaulting to `general` only when omitted/None."""
    if role_id is None or not str(role_id).strip():
        return ROLE_REGISTRY["general"]
    normalized = str(role_id).strip().lower()
    if normalized not in ROLE_REGISTRY:
        raise ValueError(
            f"Unsupported role '{role_id}'. Allowed roles: {', '.join(ROLE_REGISTRY.keys())}."
        )
    return ROLE_REGISTRY[normalized]  # type: ignore[index]


def validate_role_and_category(
    role_id: Optional[str],
    category: Optional[str],
    input_type: str = "text",
) -> tuple[RoleConfig, str]:
    """Validate role, category membership, and input type. Backend is source of truth."""
    role = resolve_role(role_id)

    if category is None or not str(category).strip():
        resolved_category = role.default_category
    else:
        normalized_cat = str(category).strip().lower()
        if normalized_cat not in role.categories:
            raise ValueError(
                f"Category '{category}' is not valid for role '{role.id}'. "
                f"Allowed categories: {', '.join(role.categories)}."
            )
        resolved_category = normalized_cat

    if input_type not in role.supported_input_types:
        raise ValueError(
            f"Input type '{input_type}' is not supported for role '{role.id}'. "
            f"Supported input types: {', '.join(role.supported_input_types)}."
        )

    return role, resolved_category


def list_roles_payload() -> List[Dict]:
    """Return role catalogue for the frontend (backend remains source of truth)."""
    return [
        {
            "id": cfg.id,
            "display_name": cfg.display_name,
            "description": cfg.description,
            "categories": cfg.categories,
            "default_category": cfg.default_category,
            "supported_input_types": cfg.supported_input_types,
            "preferred_sources": cfg.preferred_sources,
            "risk_labels": cfg.risk_labels,
            "report_schema_version": cfg.report_schema_version,
        }
        for cfg in ROLE_REGISTRY.values()
    ]
