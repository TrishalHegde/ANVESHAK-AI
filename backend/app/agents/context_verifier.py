from __future__ import annotations

from typing import List

from app.agents.research_agent import generate_search_queries
from app.schemas.context_report import ContextVerificationReport
from app.services.reverse_search_service import reverse_search_service


def verify_media_context(
    *,
    accompanying_message: str,
    extracted_claims: List[str],
    detected_language: str,
    report_language: str,
) -> ContextVerificationReport:
    """Investigate whether the media's accompanying description matches documented context.

    Strictly refuses to force MISLEADING or invent original sources when evidence is absent.
    """
    queries: List[str] = []
    if accompanying_message.strip():
        queries.extend(
            generate_search_queries(
                statement_text=accompanying_message[:400],
                statement_type="FACTUAL_CLAIM",
                detected_language=detected_language,
            )
        )
    elif extracted_claims:
        queries.extend(
            generate_search_queries(
                statement_text=extracted_claims[0][:300],
                statement_type="FACTUAL_CLAIM",
                detected_language=detected_language,
            )
        )

    appearances, pixel_reverse_performed, reverse_note = (
        reverse_search_service.search_earlier_appearances(queries[:3])
    )

    if not appearances:
        return ContextVerificationReport(
            accompanying_description=accompanying_message,
            context_accuracy="UNVERIFIED",
            original_context_summary=None,
            earlier_appearances=[],
            reverse_search_performed=pixel_reverse_performed,
            reverse_search_note=reverse_note,
            explanation=(
                "No reliable earlier appearance or independent matching source was found to confirm "
                "or refute the accompanying context. Context accuracy is marked UNVERIFIED."
            ),
        )

    return ContextVerificationReport(
        accompanying_description=accompanying_message,
        context_accuracy="UNVERIFIED",
        original_context_summary=None,
        earlier_appearances=appearances,
        reverse_search_performed=pixel_reverse_performed,
        reverse_search_note=reverse_note,
        explanation=(
            "Candidate contextual matches were retrieved via web search, but without confirmed "
            "pixel-level reverse-image matching they cannot conclusively establish an earlier "
            "unrelated event. Review the candidate sources and claim-level evidence below."
        ),
    )
