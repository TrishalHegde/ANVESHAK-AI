from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel

EvidenceDirection = Literal["supports", "contradicts", "contextual"]


class EvidenceItem(BaseModel):
    source_title: str
    source_url: str
    publisher: Optional[str] = None
    publication_date: Optional[str] = None
    relevant_excerpt: Optional[str] = None
    evidence_direction: EvidenceDirection = "contextual"
    source_type: str = "news"
    extraction_limited: bool = False
