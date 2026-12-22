from __future__ import annotations

import logging
from typing import Any, Dict, List
from urllib.parse import urlparse

from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import get_settings

logger = logging.getLogger(__name__)

# Deterministic domain tiers matching TRD Section 4 (Module 7) search priority
_OFFICIAL_DOMAINS = (
    ".gov.in",
    ".nic.in",
    ".gov",
    "pib.gov.in",
    "who.int",
    "un.org",
    "rbi.org.in",
    "eci.gov.in",
    "mohfw.gov.in",
    "sansad.in",
)
_RESEARCH_DOMAINS = (".edu", ".ac.in", "nature.com", "thelancet.com", "pubmed.ncbi.nlm.nih.gov", "arxiv.org")
_FACTCHECK_DOMAINS = (
    "altnews.in",
    "boomlive.in",
    "factcheck.org",
    "politifact.com",
    "snopes.com",
    "vishvasnews.com",
    "factly.in",
    "logicallyfacts.com",
    "newschecker.in",
)
_ESTABLISHED_NEWS = (
    "reuters.com",
    "apnews.com",
    "bbc.com",
    "bbc.co.uk",
    "thehindu.com",
    "indianexpress.com",
    "hindustantimes.com",
    "timesofindia.indiatimes.com",
    "deccanherald.com",
    "ndtv.com",
    "livemint.com",
    "economictimes.indiatimes.com",
    "prajavani.net",
    "vijaykarnataka.com",
    "bhaskar.com",
    "amarujala.com",
)


def classify_source(url: str) -> tuple[str, int]:
    """Return (source_type, priority_rank) where lower rank = higher authority."""
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]

    if any(host.endswith(d) or host == d for d in _OFFICIAL_DOMAINS):
        return ("official_government", 1)
    if any(host.endswith(d) or host == d for d in _RESEARCH_DOMAINS):
        return ("research_institution", 2)
    if any(d in host for d in _ESTABLISHED_NEWS):
        return ("established_news", 3)
    if any(d in host for d in _FACTCHECK_DOMAINS):
        return ("fact_checker", 4)
    return ("web_source", 5)


def extract_publisher(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host or "Unknown publisher"


class SearchService:
    """Wrapper around Tavily Search API with authority ranking and graceful failure."""

    def __init__(self) -> None:
        self.settings = get_settings()

    @retry(
        reraise=True,
        stop=stop_after_attempt(2),
        wait=wait_exponential(multiplier=1, min=1, max=4),
    )
    def _tavily_search(self, query: str, max_results: int) -> List[Dict[str, Any]]:
        from tavily import TavilyClient

        client = TavilyClient(api_key=self.settings.tavily_api_key.strip())
        response = client.search(
            query=query,
            search_depth="basic",
            max_results=max_results,
            include_answer=False,
            include_raw_content=False,
        )
        return response.get("results", []) or []

    def search_queries(
        self,
        queries: List[str],
        role_id: str = "general",
    ) -> tuple[List[Dict[str, Any]], List[str]]:
        """Execute multiple search queries, deduplicate by URL, rank by role & source priority.

        Returns (ranked_results, warnings).
        """
        from app.services.source_registry import rank_sources_for_role
        warnings: List[str] = []
        if not self.settings.tavily_configured:
            warnings.append("TAVILY_API_KEY is not configured; external web search was skipped.")
            return [], warnings

        seen_urls: set[str] = set()
        results: List[Dict[str, Any]] = []

        for query in queries[:3]:
            cleaned_query = query.strip()
            if not cleaned_query:
                continue
            try:
                raw_results = self._tavily_search(
                    cleaned_query, max_results=self.settings.max_search_results
                )
            except Exception as exc:
                logger.warning("Tavily search failed for query '%s': %s", cleaned_query, exc)
                warnings.append(f"Search failed for query '{cleaned_query}': {exc}")
                continue

            for item in raw_results:
                url = (item.get("url") or "").strip()
                if not url or url in seen_urls:
                    continue
                if not url.startswith(("http://", "https://")):
                    continue
                seen_urls.add(url)
                source_type, rank = classify_source(url)
                results.append(
                    {
                        "title": (item.get("title") or extract_publisher(url)).strip(),
                        "url": url,
                        "snippet": (item.get("content") or "").strip(),
                        "publisher": extract_publisher(url),
                        "publication_date": item.get("published_date"),
                        "source_type": source_type,
                        "priority_rank": rank,
                        "score": float(item.get("score") or 0.0),
                    }
                )

        # Sort deterministically by role-specific domain priority, then base authority & score
        results = rank_sources_for_role(results, role_id)  # type: ignore[arg-type]
        return results, warnings


search_service = SearchService()
