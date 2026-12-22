from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.connection import SessionLocal, get_db
from app.database.models import Evidence, Investigation, LinguisticAnalysis, Statement
from app.graph.workflow import run_investigation_workflow
from app.schemas.evidence import EvidenceItem
from app.schemas.message import (
    InvestigationCreateRequest,
    InvestigationCreateResponse,
    MessageInterpretation,
)
from app.schemas.report import (
    InvestigationReportResponse,
    LinguisticAnalysisReport,
    StatementReportItem,
)

logger = logging.getLogger(__name__)
router = APIRouter()


def _update_stage(investigation_id: str, stage: str) -> None:
    db = SessionLocal()
    try:
        inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
        if inv:
            inv.current_stage = stage
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def _execute_investigation_task(
    investigation_id: str,
    original_message: str,
    report_language: str,
    role: str = "general",
    category: str = "suspicious_message",
) -> None:
    """Background task executing the role-aware LangGraph workflow and persisting results."""
    try:
        result = run_investigation_workflow(
            investigation_id=investigation_id,
            original_message=original_message,
            report_language=report_language,
            role=role,
            category=category,
            stage_callback=lambda stage: _update_stage(investigation_id, stage),
        )
    except Exception as exc:
        logger.exception("Investigation %s failed", investigation_id)
        db = SessionLocal()
        try:
            inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
            if inv:
                inv.status = "failed"
                inv.current_stage = "failed"
                inv.error_message = str(exc)[:600]
                db.commit()
        finally:
            db.close()
        return

    db = SessionLocal()
    try:
        inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
        if not inv:
            return

        inv.detected_language = result.get("detected_language")
        inv.overall_verdict = result.get("overall_verdict", "UNVERIFIED")
        inv.summary = result.get("summary")
        inv.recommendation = result.get("recommendation")
        inv.interpretation = result.get("interpretation")
        inv.model_name = result.get("model_name")
        inv.prompt_version = result.get("prompt_version")
        inv.domain_analysis = result.get("domain_analysis")
        inv.risk_classification = result.get("risk_classification")
        inv.report_schema_version = result.get("report_schema_version", "1.0")
        inv.status = "completed"
        inv.current_stage = "completed"

        # Save linguistic analysis (separate table)
        ling = result.get("linguistic_analysis") or {}
        db.add(
            LinguisticAnalysis(
                investigation_id=inv.id,
                critical_phrases=ling.get("critical_phrases") or [],
                emotion_analysis=ling.get("emotion_analysis") or [],
                behavioural_patterns=ling.get("behavioural_patterns") or [],
            )
        )

        # Save statements and their evidence records
        for stmt_data in result.get("evaluated_statements") or []:
            stmt_row = Statement(
                investigation_id=inv.id,
                statement_code=stmt_data.get("statement_code"),
                statement_text=stmt_data.get("statement_text", ""),
                statement_type=stmt_data.get("statement_type", "FACTUAL_CLAIM"),
                attributed_entity=stmt_data.get("attributed_entity"),
                attribution_status=stmt_data.get("attribution_status"),
                verdict=stmt_data.get("verdict"),
                explanation=stmt_data.get("explanation"),
                evidence_status=stmt_data.get("evidence_status"),
            )
            db.add(stmt_row)
            db.flush()

            for ev in stmt_data.get("evidence") or []:
                db.add(
                    Evidence(
                        statement_id=stmt_row.id,
                        source_title=ev.get("source_title", "Source")[:512],
                        source_url=ev.get("source_url", ""),
                        publisher=(ev.get("publisher") or None),
                        publication_date=(ev.get("publication_date") or None),
                        relevant_excerpt=ev.get("relevant_excerpt"),
                        evidence_direction=ev.get("evidence_direction", "contextual"),
                        source_type=ev.get("source_type", "web_source"),
                    )
                )

        db.commit()
    except Exception as exc:
        db.rollback()
        logger.exception("Failed saving investigation %s results", investigation_id)
        inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
        if inv:
            inv.status = "failed"
            inv.error_message = f"Database persistence error: {exc}"[:600]
            db.commit()
    finally:
        db.close()


@router.get("/roles")
def get_roles():
    """Return the centralized backend role & category registry."""
    from app.core.roles import list_roles_payload

    return {"roles": list_roles_payload()}


@router.post(
    "/investigations",
    response_model=InvestigationCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
def create_investigation(
    payload: InvestigationCreateRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    from app.core.roles import validate_role_and_category

    settings = get_settings()
    if len(payload.message) > settings.max_message_length:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Message exceeds maximum allowed length of {settings.max_message_length} characters.",
        )

    try:
        role_cfg, resolved_category = validate_role_and_category(
            payload.role, payload.category, input_type="text"
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    investigation = Investigation(
        original_message=payload.message,
        report_language=payload.report_language,
        role=role_cfg.id,
        category=resolved_category,
        report_schema_version=role_cfg.report_schema_version,
        status="processing",
        current_stage="queued",
        model_name=settings.groq_model,
        prompt_version=settings.prompt_version,
    )
    db.add(investigation)
    db.commit()
    db.refresh(investigation)

    background_tasks.add_task(
        _execute_investigation_task,
        investigation.id,
        investigation.original_message,
        investigation.report_language,
        investigation.role,
        investigation.category,
    )

    return InvestigationCreateResponse(
        investigation_id=investigation.id,
        status="processing",
    )


@router.get(
    "/investigations/{investigation_id}",
    response_model=InvestigationReportResponse,
)
def get_investigation(investigation_id: str, db: Session = Depends(get_db)):
    inv = db.query(Investigation).filter(Investigation.id == investigation_id).first()
    if not inv:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigation not found.",
        )

    statement_items: List[StatementReportItem] = []
    sources_map: dict[str, EvidenceItem] = {}

    for stmt in inv.statements:
        ev_items: List[EvidenceItem] = []
        for ev in stmt.evidence_records:
            item = EvidenceItem(
                source_title=ev.source_title,
                source_url=ev.source_url,
                publisher=ev.publisher,
                publication_date=ev.publication_date,
                relevant_excerpt=ev.relevant_excerpt,
                evidence_direction=ev.evidence_direction,  # type: ignore[arg-type]
                source_type=ev.source_type,
            )
            ev_items.append(item)
            if ev.source_url not in sources_map:
                sources_map[ev.source_url] = item

        statement_items.append(
            StatementReportItem(
                id=stmt.id,
                statement_code=stmt.statement_code,
                statement_text=stmt.statement_text,
                statement_type=stmt.statement_type,
                attributed_entity=stmt.attributed_entity,
                attribution_status=stmt.attribution_status,
                verdict=stmt.verdict,
                explanation=stmt.explanation,
                evidence_status=stmt.evidence_status,
                evidence=ev_items,
            )
        )

    ling = inv.linguistic_analysis
    linguistic_report = LinguisticAnalysisReport(
        critical_phrases=(ling.critical_phrases or []) if ling else [],
        emotion_analysis=(ling.emotion_analysis or []) if ling else [],
        behavioural_patterns=(ling.behavioural_patterns or []) if ling else [],
    )

    interpretation = (
        MessageInterpretation.model_validate(inv.interpretation)
        if inv.interpretation
        else None
    )

    return InvestigationReportResponse(
        investigation_id=inv.id,
        status=inv.status,
        current_stage=inv.current_stage,
        role=inv.role or "general",
        category=inv.category or "suspicious_message",
        report_schema_version=inv.report_schema_version or "1.0",
        risk_classification=inv.risk_classification,
        domain_analysis=inv.domain_analysis,
        original_message=inv.original_message,
        verdict=inv.overall_verdict,
        summary=inv.summary,
        recommendation=inv.recommendation,
        language=inv.detected_language,
        report_language=inv.report_language,
        interpretation=interpretation,
        statements=statement_items,
        linguistic_analysis=linguistic_report,
        sources=list(sources_map.values()),
        metadata={
            "model_name": inv.model_name,
            "prompt_version": inv.prompt_version,
        },
        error_message=inv.error_message,
        created_at=inv.created_at.isoformat() if inv.created_at else None,
    )
