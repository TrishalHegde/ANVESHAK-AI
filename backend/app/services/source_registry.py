from __future__ import annotations

from typing import Any, Dict, List
from urllib.parse import urlparse

from app.core.roles import ROLE_REGISTRY, RoleId


def _hostname(url: str) -> str:
    host = (urlparse(url).hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return host


def rank_sources_for_role(
    results: List[Dict[str, Any]],
    role_id: RoleId = "general",
) -> List[Dict[str, Any]]:
    """Deterministically re-rank search results according to the active role's source priorities.

    Note: Matching a domain string boosts priority for inspection ONLY — it never marks a claim
    verified without evaluating the actual content.
    """
    cfg = ROLE_REGISTRY.get(role_id, ROLE_REGISTRY["general"])
    priority_domains = cfg.priority_domains

    def _score_item(item: Dict[str, Any]) -> tuple[int, int, float]:
        host = _hostname(item.get("url", ""))
        matched_role_priority = 1
        for d in priority_domains:
            if d.startswith("."):
                if host.endswith(d):
                    matched_role_priority = 0
                    break
            elif host == d or host.endswith(f".{d}"):
                matched_role_priority = 0
                break
        base_rank = int(item.get("priority_rank", 5))
        rel_score = float(item.get("score", 0.0))
        return (matched_role_priority, base_rank, -rel_score)

    ranked = list(results)
    for item in ranked:
        host = _hostname(item.get("url", ""))
        item["role_priority_match"] = any(
            (host.endswith(d) if d.startswith(".") else (host == d or host.endswith(f".{d}")))
            for d in priority_domains
        )
    ranked.sort(key=_score_item)
    return ranked
