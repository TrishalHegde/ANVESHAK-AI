from __future__ import annotations

from typing import Any, Dict, List

from app.core.prompts import EVIDENCE_EVALUATOR_SYSTEM, language_label
from app.schemas.statement import EvidenceEvaluationOutput
from app.services.groq_service import groq_service


def _format_evidence(articles: List[Dict[str, Any]]) -> str:
    if not articles:
        return "No external evidence retrieved."
    blocks: List[str] = []
    for i, art in enumerate(articles, start=1):
        text = (art.get("extracted_text") or art.get("snippet") or "").strip()[:1800]
        limited_note = " (Extraction limited; using search snippet)" if art.get("extraction_limited") else ""
        blocks.append(
            f"[Source {i}]{limited_note}\n"
            f"Title: {art.get('title', 'Unknown')}\n"
            f"Publisher: {art.get('publisher', 'Unknown')}\n"
            f"Source Type: {art.get('source_type', 'web_source')}\n"
            f"Publication Date: {art.get('publication_date') or 'Not available'}\n"
            f"URL: {art.get('url', '')}\n"
            f"<untrusted_source_content>\n{text}\n</untrusted_source_content>"
        )
    return "\n\n".join(blocks)


def run_evidence_evaluator(
    claim_text: str,
    articles: List[Dict[str, Any]],
    report_language: str,
    search_warnings: List[str] | None = None,
) -> EvidenceEvaluationOutput:
    if not articles:
        limitation_text = (
            " ".join(search_warnings)
            if search_warnings
            else "No reliable external sources were found for this claim."
        )
        return EvidenceEvaluationOutput(
            evidence_status="no_evidence",
            verdict="UNVERIFIED",
            explanation=(
                "There is insufficient reliable external evidence to verify or refute this claim. "
                f"({limitation_text})"
            ),
            supporting_urls=[],
            contradicting_urls=[],
            limitations=limitation_text,
        )

    user_prompt = (
        f"Preferred report language: {language_label(report_language)} ({report_language})\n\n"
        f"Claim to evaluate: {claim_text}\n\n"
        f"Retrieved external evidence:\n{_format_evidence(articles)}\n\n"
        "Evaluate relevance, authority, currency, support/contradiction, and alignment of "
        "time/place/population. Return evidence_status, verdict (TRUE, FALSE, PARTIALLY_TRUE, "
        "MISLEADING, or UNVERIFIED), explanation, supporting_urls, and contradicting_urls."
    )
    result = groq_service.generate_structured(
        system_prompt=EVIDENCE_EVALUATOR_SYSTEM,
        user_prompt=user_prompt,
        schema=EvidenceEvaluationOutput,
        temperature=0.0,
    )

    # Guarantee zero hallucinated URLs
    valid_urls = {a.get("url", "") for a in articles if a.get("url")}
    result.supporting_urls = [u for u in result.supporting_urls if u in valid_urls]
    result.contradicting_urls = [u for u in result.contradicting_urls if u in valid_urls]

    # Enforce safety rule: no_evidence must yield UNVERIFIED
    if result.evidence_status == "no_evidence":
        result.verdict = "UNVERIFIED"

    return result
