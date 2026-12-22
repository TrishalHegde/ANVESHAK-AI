from __future__ import annotations

from typing import Any, Dict, List

from app.core.prompts import ATTRIBUTION_EVALUATOR_SYSTEM, language_label
from app.schemas.statement import AttributionEvaluationOutput
from app.services.groq_service import groq_service


def _format_sources(articles: List[Dict[str, Any]]) -> str:
    if not articles:
        return "No external sources were retrieved."
    parts: List[str] = []
    for i, art in enumerate(articles, start=1):
        text = (art.get("extracted_text") or art.get("snippet") or "").strip()[:1800]
        parts.append(
            f"[Source {i}]\n"
            f"Title: {art.get('title', 'Unknown')}\n"
            f"Publisher: {art.get('publisher', 'Unknown')}\n"
            f"Type: {art.get('source_type', 'web_source')}\n"
            f"Date: {art.get('publication_date') or 'Not available'}\n"
            f"URL: {art.get('url', '')}\n"
            f"<untrusted_source_content>\n{text}\n</untrusted_source_content>"
        )
    return "\n\n".join(parts)


def run_attribution_verifier(
    statement_text: str,
    attributed_entity: str | None,
    alleged_quote: str | None,
    articles: List[Dict[str, Any]],
    report_language: str,
) -> AttributionEvaluationOutput:
    if not articles:
        return AttributionEvaluationOutput(
            attribution_status="UNVERIFIED",
            explanation=(
                "Insufficient accessible evidence was found to confirm or refute whether "
                "this statement was made by the attributed person or organisation."
            ),
            supporting_urls=[],
            contradicting_urls=[],
        )

    user_prompt = (
        f"Preferred report language: {language_label(report_language)} ({report_language})\n\n"
        f"Attributed statement: {statement_text}\n"
        f"Attributed person/organisation: {attributed_entity or 'Not specified'}\n"
        f"Alleged quotation: {alleged_quote or statement_text}\n\n"
        f"Retrieved external sources:\n{_format_sources(articles)}\n\n"
        "Compare the wording, date, and context against the retrieved sources and determine "
        "attribution_status (VERIFIED, PARTIALLY_VERIFIED, MISATTRIBUTED, NOT_VERIFIED, or UNVERIFIED)."
    )
    result = groq_service.generate_structured(
        system_prompt=ATTRIBUTION_EVALUATOR_SYSTEM,
        user_prompt=user_prompt,
        schema=AttributionEvaluationOutput,
        temperature=0.0,
    )
    valid_urls = {a.get("url", "") for a in articles if a.get("url")}
    result.supporting_urls = [u for u in result.supporting_urls if u in valid_urls]
    result.contradicting_urls = [u for u in result.contradicting_urls if u in valid_urls]
    return result
