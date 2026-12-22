from __future__ import annotations

from typing import Dict, List

from app.schemas.evidence import EvidenceItem


def build_citations_from_articles(
    articles: List[Dict],
    supporting_urls: List[str],
    contradicting_urls: List[str],
) -> List[EvidenceItem]:
    """Build verified EvidenceItem list strictly from retrieved URLs (never hallucinated)."""
    support_set = set(supporting_urls or [])
    contra_set = set(contradicting_urls or [])
    citations: List[EvidenceItem] = []

    for art in articles:
        url = art.get("url", "")
        if not url:
            continue
        if url in contra_set:
            direction = "contradicts"
        elif url in support_set:
            direction = "supports"
        else:
            direction = "contextual"

        excerpt = (art.get("excerpt") or art.get("snippet") or "").strip()
        if len(excerpt) > 420:
            excerpt = excerpt[:417] + "..."

        citations.append(
            EvidenceItem(
                source_title=art.get("title") or art.get("publisher") or "Source",
                source_url=url,
                publisher=art.get("publisher"),
                publication_date=art.get("publication_date"),
                relevant_excerpt=excerpt or None,
                evidence_direction=direction,  # type: ignore[arg-type]
                source_type=art.get("source_type") or "web_source",
                extraction_limited=bool(art.get("extraction_limited", False)),
            )
        )

    return citations


def deduplicate_sources(all_items: List[EvidenceItem]) -> List[EvidenceItem]:
    seen: set[str] = set()
    unique: List[EvidenceItem] = []
    for item in all_items:
        if item.source_url in seen:
            continue
        seen.add(item.source_url)
        unique.append(item)
    return unique
