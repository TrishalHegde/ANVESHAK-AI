from __future__ import annotations

import logging
from typing import List, Tuple

from app.core.config import get_settings
from app.schemas.media import EarlierAppearance
from app.services.search_service import search_service

logger = logging.getLogger(__name__)


class ReverseSearchService:
    """Investigates earlier media appearances honestly.

    IMPORTANT:
    - Does NOT pretend to run a pixel-level global reverse-image search unless a
      dedicated reverse-image search API (`REVERSE_SEARCH_API_KEY`) is integrated.
    - Uses Tavily web search for textual/contextual earlier-appearance leads and
      explicitly tags them as `unverified_match` / `related_footage`.
    """

    def search_earlier_appearances(
        self,
        queries: List[str],
    ) -> Tuple[List[EarlierAppearance], bool, str]:
        settings = get_settings()
        pixel_reverse_available = bool(settings.reverse_search_api_key.strip())

        if not queries:
            return (
                [],
                False,
                "No searchable text or contextual queries were available.",
            )

        results, warnings = search_service.search_queries(queries)
        appearances: List[EarlierAppearance] = []
        for item in results[:6]:
            appearances.append(
                EarlierAppearance(
                    title=item.get("title", "Source"),
                    url=item.get("url", ""),
                    publisher=item.get("publisher"),
                    publication_date=item.get("publication_date"),
                    match_type="unverified_match",
                    similarity_note=(
                        "Candidate discovered via text/context search only; "
                        "pixel-level reverse-image matching was not performed."
                    ),
                    excerpt=(item.get("snippet") or "")[:300] or None,
                )
            )

        note = (
            "Pixel-level reverse-image search API is not configured. "
            "Candidate earlier appearances below were retrieved via Tavily text/context search "
            "and must not be treated as exact visual matches without independent confirmation."
            if not pixel_reverse_available
            else "Reverse search executed."
        )
        if warnings:
            note = f"{note} ({'; '.join(warnings)})"

        return appearances, pixel_reverse_available, note


reverse_search_service = ReverseSearchService()
