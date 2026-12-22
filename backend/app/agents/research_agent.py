from __future__ import annotations

from typing import List

from app.core.prompts import SEARCH_QUERY_SYSTEM
from app.schemas.statement import SearchQueryOutput
from app.services.groq_service import groq_service


def generate_search_queries(
    statement_text: str,
    statement_type: str,
    detected_language: str,
    attributed_entity: str | None = None,
) -> List[str]:
    """Generate 2-3 neutral, focused search queries for a claim or attribution."""
    extra = f"\nAttributed person/organisation: {attributed_entity}" if attributed_entity else ""
    user_prompt = (
        f"Original language: {detected_language}\n"
        f"Statement type: {statement_type}{extra}\n"
        f"Statement: {statement_text}\n\n"
        "Generate 2 to 3 neutral search queries prioritizing official sources, primary "
        "publications, speeches, and reputable news or fact-checkers."
    )
    try:
        output = groq_service.generate_structured(
            system_prompt=SEARCH_QUERY_SYSTEM,
            user_prompt=user_prompt,
            schema=SearchQueryOutput,
            temperature=0.1,
        )
        queries = [q.strip() for q in output.queries if q and q.strip()]
        return queries[:3] if queries else [statement_text[:200]]
    except Exception:
        return [statement_text[:200]]
