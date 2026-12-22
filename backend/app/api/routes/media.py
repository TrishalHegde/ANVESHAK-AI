from __future__ import annotations

import logging
import shutil
from collections import defaultdict, deque
from pathlib import Path
from time import monotonic
from typing import Deque, Dict, Optional

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    UploadFile,
    status,
)
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.database.connection import SessionLocal, get_db
from app.database.models import MediaInvestigation
from app.graph.media_workflow import run_media_investigation_workflow
from app.schemas.context_report import (
    MediaInvestigationCreateResponse,
    MediaInvestigationReportResponse,
)
from app.services.media_service import (
    MediaValidationError,
    cleanup_temp_file,
    get_storage_dir,
    save_secure_temp_file,
    validate_upload,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/media")

# Simple in-memory per-IP upload rate limiter for MVP
_upload_timestamps: Dict[str, Deque[float]] = defaultdict(deque)


def _check_rate_limit(client_key: str) -> None:
    limit = get_settings().media_upload_rate_limit_per_minute
    now = monotonic()
    window = 60.0
    dq = _upload_timestamps[client_key]
    while dq and now - dq[0] > window:
        dq.popleft()
    if len(dq) >= limit:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many media uploads. Please wait a minute before trying again.",
        )
    dq.append(now)


def _update_media_stage(investigation_id: str, stage: str) -> None:
    db = SessionLocal()
    try:
        row = db.query(MediaInvestigation).filter(MediaInvestigation.id == investigation_id).first()
        if row:
            row.current_stage = stage
            db.commit()
    except Exception:
        db.rollback()
    finally:
        db.close()


def _execute_media_task(
    investigation_id: str,
    media_type: str,
    temp_path: Path,
    mime_type: str,
    accompanying_message: str,
    report_language: str,
) -> None:
    work_dir = get_storage_dir() / f"work_{investigation_id}"
    try:
        result = run_media_investigation_workflow(
            investigation_id=investigation_id,
            media_type=media_type,
            file_path=temp_path,
            mime_type=mime_type,
            work_dir=work_dir,
            accompanying_message=accompanying_message,
            report_language=report_language,
            stage_callback=lambda s: _update_media_stage(investigation_id, s),
        )
    except Exception as exc:
        logger.exception("Media investigation %s failed", investigation_id)
        db = SessionLocal()
        try:
            row = db.query(MediaInvestigation).filter(MediaInvestigation.id == investigation_id).first()
            if row:
                row.status = "failed"
                row.current_stage = "failed"
                row.error_message = str(exc)[:600]
                db.commit()
        finally:
            db.close()
        return
    finally:
        # Enforce safe temporary file cleanup (do not retain private uploads permanently)
        cleanup_temp_file(temp_path)
        shutil.rmtree(work_dir, ignore_errors=True)

    db = SessionLocal()
    try:
        row = db.query(MediaInvestigation).filter(MediaInvestigation.id == investigation_id).first()
        if not row:
            return
        row.status = "completed"
        row.current_stage = "completed"
        row.detected_language = result.get("detected_language")
        row.media_info = result.get("media_info")
        row.ocr_result = result.get("ocr_result")
        row.visual_observation = result.get("visual_observation")
        row.transcript = result.get("transcript")
        row.cross_modal_signals = result.get("cross_modal_signals")
        row.authenticity_report = result.get("authenticity_report")
        row.context_report = result.get("context_report")
        row.statements_data = result.get("evaluated_statements")
        row.timeline_data = result.get("timeline")
        row.evidence_data = result.get("evidence")
        row.final_assessment = result.get("final_assessment")
        row.summary = result.get("summary")
        row.recommendation = result.get("recommendation")
        row.model_name = result.get("model_name")
        row.prompt_version = result.get("prompt_version")
        db.commit()
    except Exception as exc:
        db.rollback()
        logger.exception("Failed saving media investigation %s", investigation_id)
    finally:
        db.close()


@router.post(
    "/investigations",
    response_model=MediaInvestigationCreateResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_media_investigation(
    request: Request,
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    accompanying_message: str = Form(""),
    report_language: str = Form("en"),
    expected_media_type: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    client_host = request.client.host if request.client else "unknown"
    _check_rate_limit(client_host)

    content = await file.read()
    expected = expected_media_type if expected_media_type in ("image", "video") else None
    try:
        media_type, mime_type, safe_ext = validate_upload(content, expected)  # type: ignore[arg-type]
    except MediaValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    temp_path = save_secure_temp_file(content, safe_ext)
    settings = get_settings()
    cleaned_msg = accompanying_message.strip()[: settings.max_message_length]
    cleaned_lang = report_language.strip().lower() or "en"

    row = MediaInvestigation(
        media_type=media_type,
        status="processing",
        current_stage="queued",
        report_language=cleaned_lang,
        accompanying_message=cleaned_msg,
        model_name=settings.groq_model,
        prompt_version=settings.prompt_version,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    background_tasks.add_task(
        _execute_media_task,
        row.id,
        media_type,
        temp_path,
        mime_type,
        cleaned_msg,
        cleaned_lang,
    )

    return MediaInvestigationCreateResponse(
        investigation_id=row.id,
        media_type=media_type,
        status="processing",
    )


@router.get(
    "/investigations/{investigation_id}",
    response_model=MediaInvestigationReportResponse,
)
def get_media_investigation(investigation_id: str, db: Session = Depends(get_db)):
    row = db.query(MediaInvestigation).filter(MediaInvestigation.id == investigation_id).first()
    if not row:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Media investigation not found.",
        )

    return MediaInvestigationReportResponse(
        investigation_id=row.id,
        media_type=row.media_type,  # type: ignore[arg-type]
        status=row.status,
        current_stage=row.current_stage,
        report_language=row.report_language,
        detected_language=row.detected_language,
        accompanying_message=row.accompanying_message or "",
        media_info=row.media_info,  # type: ignore[arg-type]
        ocr=row.ocr_result,  # type: ignore[arg-type]
        visual_observation=row.visual_observation,  # type: ignore[arg-type]
        transcript=row.transcript,  # type: ignore[arg-type]
        cross_modal_signals=row.cross_modal_signals or [],  # type: ignore[arg-type]
        authenticity=row.authenticity_report,  # type: ignore[arg-type]
        context_verification=row.context_report,  # type: ignore[arg-type]
        statements=row.statements_data or [],  # type: ignore[arg-type]
        timeline=row.timeline_data or [],  # type: ignore[arg-type]
        evidence=row.evidence_data or [],  # type: ignore[arg-type]
        final_assessment=row.final_assessment,  # type: ignore[arg-type]
        summary=row.summary,
        recommendation=row.recommendation,
        metadata={
            "model_name": row.model_name,
            "prompt_version": row.prompt_version,
        },
        error_message=row.error_message,
        created_at=row.created_at.isoformat() if row.created_at else None,
    )


@router.get("/investigations/{investigation_id}/timeline")
def get_media_timeline(investigation_id: str, db: Session = Depends(get_db)):
    row = db.query(MediaInvestigation).filter(MediaInvestigation.id == investigation_id).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media investigation not found.")
    return {"investigation_id": row.id, "media_type": row.media_type, "timeline": row.timeline_data or []}


@router.get("/investigations/{investigation_id}/evidence")
def get_media_evidence(investigation_id: str, db: Session = Depends(get_db)):
    row = db.query(MediaInvestigation).filter(MediaInvestigation.id == investigation_id).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Media investigation not found.")
    return {"investigation_id": row.id, "evidence": row.evidence_data or []}
