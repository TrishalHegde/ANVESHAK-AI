from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, List, Optional

from sqlalchemy import JSON, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _new_uuid() -> str:
    return str(uuid.uuid4())


class Investigation(Base):
    """Table 1: investigations (TRD Section 10)."""

    __tablename__ = "investigations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    original_message: Mapped[str] = mapped_column(Text, nullable=False)
    detected_language: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    report_language: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    overall_verdict: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="processing")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_utcnow)

    # Traceability & report metadata
    recommendation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    interpretation: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    model_name: Mapped[Optional[str]] = mapped_column(String(128), nullable=True)
    prompt_version: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    current_stage: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    statements: Mapped[List["Statement"]] = relationship(
        "Statement", back_populates="investigation", cascade="all, delete-orphan"
    )
    linguistic_analysis: Mapped[Optional["LinguisticAnalysis"]] = relationship(
        "LinguisticAnalysis",
        back_populates="investigation",
        uselist=False,
        cascade="all, delete-orphan",
    )


class Statement(Base):
    """Table 2: statements (TRD Section 10)."""

    __tablename__ = "statements"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    investigation_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("investigations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    statement_code: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    statement_text: Mapped[str] = mapped_column(Text, nullable=False)
    statement_type: Mapped[str] = mapped_column(String(32), nullable=False)
    attributed_entity: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    attribution_status: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    verdict: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_status: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)

    investigation: Mapped["Investigation"] = relationship("Investigation", back_populates="statements")
    evidence_records: Mapped[List["Evidence"]] = relationship(
        "Evidence", back_populates="statement", cascade="all, delete-orphan"
    )


class Evidence(Base):
    """Table 3: evidence (TRD Section 10)."""

    __tablename__ = "evidence"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    statement_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("statements.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_title: Mapped[str] = mapped_column(String(512), nullable=False)
    source_url: Mapped[str] = mapped_column(Text, nullable=False)
    publisher: Mapped[Optional[str]] = mapped_column(String(256), nullable=True)
    publication_date: Mapped[Optional[str]] = mapped_column(String(64), nullable=True)
    relevant_excerpt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    evidence_direction: Mapped[str] = mapped_column(String(32), nullable=False, default="contextual")
    source_type: Mapped[str] = mapped_column(String(64), nullable=False, default="news")

    statement: Mapped["Statement"] = relationship("Statement", back_populates="evidence_records")


class LinguisticAnalysis(Base):
    """Table 4: linguistic_analysis (TRD Section 10)."""

    __tablename__ = "linguistic_analysis"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=_new_uuid)
    investigation_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("investigations.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )
    critical_phrases: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    emotion_analysis: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)
    behavioural_patterns: Mapped[Optional[list[dict[str, Any]]]] = mapped_column(JSON, nullable=True)

    investigation: Mapped["Investigation"] = relationship(
        "Investigation", back_populates="linguistic_analysis"
    )
