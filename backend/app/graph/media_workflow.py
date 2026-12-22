from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from app.agents.context_verifier import verify_media_context
from app.agents.evidence_evaluator import run_evidence_evaluator
from app.agents.image_analyzer import analyze_image
from app.agents.media_authenticity_analyzer import run_media_authenticity_analyzer
from app.agents.message_interpreter import run_message_interpreter
from app.agents.research_agent import generate_search_queries
from app.agents.statement_extractor import run_statement_extractor
from app.agents.verdict_generator import compute_overall_verdict, synthesize_final_report
from app.agents.video_analyzer import analyze_video
from app.core.config import get_settings
from app.schemas.context_report import FinalMultidimensionalAssessment
from app.schemas.evidence import EvidenceItem
from app.services.article_service import article_service
from app.services.citation_service import build_citations_from_articles, deduplicate_sources
from app.services.groq_service import groq_service
from app.services.search_service import search_service

logger = logging.getLogger(__name__)


class MediaInvestigationState(TypedDict, total=False):
    investigation_id: str
    media_type: str
    file_path: str
    mime_type: str
    work_dir: str
    accompanying_message: str
    report_language: str
    detected_language: str

    media_info: Dict[str, Any]
    ocr_result: Dict[str, Any]
    visual_observation: Dict[str, Any]
    transcript: Dict[str, Any]
    cross_modal_signals: List[Dict[str, Any]]
    timeline: List[Dict[str, Any]]
    authenticity_report: Dict[str, Any]
    context_report: Dict[str, Any]

    combined_text: str
    evaluated_statements: List[Dict[str, Any]]
    evidence: List[Dict[str, Any]]
    final_assessment: Dict[str, Any]
    summary: str
    recommendation: str
    model_name: str
    prompt_version: str
    stage_callback: Optional[Callable[[str], None]]


def _notify(state: MediaInvestigationState, stage: str) -> None:
    cb = state.get("stage_callback")
    if cb:
        try:
            cb(stage)
        except Exception:
            pass


def _media_extraction_node(state: MediaInvestigationState) -> Dict[str, Any]:
    media_type = state["media_type"]
    path = Path(state["file_path"])
    mime = state["mime_type"]
    msg = state.get("accompanying_message", "")

    if media_type == "video":
        _notify(state, "processing_video")
        meta, ocr, vis, transcript, timeline, signals = analyze_video(
            video_path=path,
            mime_type=mime,
            work_dir=Path(state["work_dir"]),
            accompanying_message=msg,
        )
        return {
            "media_info": meta.model_dump(),
            "ocr_result": ocr.model_dump(),
            "visual_observation": vis.model_dump(),
            "transcript": transcript.model_dump(),
            "timeline": [t.model_dump() for t in timeline],
            "cross_modal_signals": [s.model_dump() for s in signals],
        }

    _notify(state, "processing_image")
    meta, ocr, vis = analyze_image(image_path=path, mime_type=mime)
    return {
        "media_info": meta.model_dump(),
        "ocr_result": ocr.model_dump(),
        "visual_observation": vis.model_dump(),
        "transcript": {"status": "unavailable", "full_text": "", "segments": []},
        "timeline": [],
        "cross_modal_signals": [],
    }


def _authenticity_node(state: MediaInvestigationState) -> Dict[str, Any]:
    _notify(state, "assessing_authenticity")
    from app.schemas.media import MediaMetadata

    meta = MediaMetadata.model_validate(state["media_info"])
    frame_paths: List[Path] = []
    if state.get("media_type") == "video" and state.get("work_dir"):
        frames_dir = Path(state["work_dir"]) / "frames"
        if frames_dir.exists():
            frame_paths = sorted(frames_dir.glob("frame_*.jpg"))
    report = run_media_authenticity_analyzer(
        Path(state["file_path"]),
        meta,
        frame_paths=frame_paths,
    )
    return {"authenticity_report": report.model_dump()}


def _claim_and_context_node(state: MediaInvestigationState) -> Dict[str, Any]:
    _notify(state, "extracting_claims")
    msg = (state.get("accompanying_message") or "").strip()
    ocr_text = ((state.get("ocr_result") or {}).get("raw_text") or "").strip()
    transcript_text = ((state.get("transcript") or {}).get("full_text") or "").strip()
    vis_text = ((state.get("visual_observation") or {}).get("observable_description") or "").strip()

    sections: List[str] = []
    if msg:
        sections.append(f"Accompanying message: {msg}")
    if ocr_text:
        sections.append(f"Visible text (OCR): {ocr_text}")
    if transcript_text:
        sections.append(f"Spoken audio transcript: {transcript_text}")
    if vis_text:
        sections.append(f"Observable visual description: {vis_text}")

    combined = "\n\n".join(sections).strip()
    report_lang = state["report_language"]
    detected_lang = "en"
    evaluated_statements: List[Dict[str, Any]] = []
    all_evidence: List[EvidenceItem] = []

    if combined and get_settings().groq_configured:
        try:
            interp = run_message_interpreter(combined[:4500], report_lang)
            detected_lang = interp.language or "en"
            extracted = run_statement_extractor(combined[:4500], detected_lang, report_lang)

            _notify(state, "researching_claims")
            settings = get_settings()
            for stmt in extracted.statements:
                if stmt.type in ("FACTUAL_CLAIM", "ATTRIBUTION_CLAIM", "MIXED"):
                    queries = generate_search_queries(
                        statement_text=stmt.text,
                        statement_type=stmt.type,
                        detected_language=detected_lang,
                        attributed_entity=stmt.attributed_entity,
                    )
                    results, warnings = search_service.search_queries(queries)
                    articles: List[Dict[str, Any]] = []
                    for r in results[: settings.max_articles_per_claim]:
                        fetched = article_service.fetch_article(r["url"], r.get("snippet", ""))
                        articles.append(
                            {
                                "title": fetched.get("title") or r.get("title"),
                                "url": r["url"],
                                "publisher": r.get("publisher"),
                                "publication_date": fetched.get("publication_date") or r.get("publication_date"),
                                "source_type": r.get("source_type", "web_source"),
                                "snippet": r.get("snippet", ""),
                                "extracted_text": fetched.get("text") or r.get("snippet", ""),
                                "excerpt": (fetched.get("text") or r.get("snippet", ""))[:420],
                                "extraction_limited": bool(fetched.get("extraction_limited", False)),
                            }
                        )
                    ev_eval = run_evidence_evaluator(
                        claim_text=stmt.text,
                        articles=articles,
                        report_language=report_lang,
                        search_warnings=warnings,
                    )
                    citations = build_citations_from_articles(
                        articles, ev_eval.supporting_urls, ev_eval.contradicting_urls
                    )
                    all_evidence.extend(citations)
                    evaluated_statements.append(
                        {
                            "id": stmt.id,
                            "statement_code": stmt.id,
                            "statement_text": stmt.text,
                            "statement_type": stmt.type,
                            "attributed_entity": stmt.attributed_entity,
                            "attribution_status": "UNVERIFIED" if stmt.type == "ATTRIBUTION_CLAIM" else None,
                            "verdict": ev_eval.verdict,
                            "explanation": ev_eval.explanation,
                            "evidence_status": ev_eval.evidence_status,
                            "evidence": [c.model_dump() for c in citations],
                        }
                    )
                else:
                    evaluated_statements.append(
                        {
                            "id": stmt.id,
                            "statement_code": stmt.id,
                            "statement_text": stmt.text,
                            "statement_type": stmt.type,
                            "verdict": "OPINION" if stmt.type == "OPINION" else None,
                            "explanation": (
                                "Subjective opinion — not assigned a true/false verdict."
                                if stmt.type == "OPINION"
                                else f"Classified as {stmt.type}; skipped factual verification."
                            ),
                            "evidence": [],
                        }
                    )
        except Exception as exc:
            logger.warning("Media claim extraction/research failed: %s", exc)

    _notify(state, "verifying_context")
    context_report = verify_media_context(
        accompanying_message=msg,
        extracted_claims=[s["statement_text"] for s in evaluated_statements],
        detected_language=detected_lang,
        report_language=report_lang,
    )

    unique_sources = deduplicate_sources(all_evidence)

    return {
        "combined_text": combined,
        "detected_language": detected_lang,
        "evaluated_statements": evaluated_statements,
        "evidence": [s.model_dump() for s in unique_sources],
        "context_report": context_report.model_dump(),
        "model_name": groq_service.model_name,
        "prompt_version": groq_service.prompt_version,
    }


def _final_report_node(state: MediaInvestigationState) -> Dict[str, Any]:
    _notify(state, "generating_report")
    auth = state.get("authenticity_report") or {}
    ctx = state.get("context_report") or {}
    evaluated = state.get("evaluated_statements") or []

    claim_overall = compute_overall_verdict(evaluated) if evaluated else "UNVERIFIED"
    has_attr = any(s.get("statement_type") == "ATTRIBUTION_CLAIM" for s in evaluated)

    final_assessment = FinalMultidimensionalAssessment(
        media_authenticity=auth.get("overall_label", "NOT_ASSESSED"),
        context_accuracy=ctx.get("context_accuracy", "UNVERIFIED"),
        claim_accuracy=claim_overall,
        attribution_accuracy="UNVERIFIED" if has_attr else "NOT_ASSESSED",
        provenance_status=(auth.get("provenance") or {}).get("c2pa_status", "UNAVAILABLE"),
    )

    combined_text = state.get("combined_text") or ""
    if combined_text and get_settings().groq_configured:
        synthesis = synthesize_final_report(
            original_message=combined_text[:3000],
            overall_verdict=claim_overall,
            evaluated_statements=evaluated,
            report_language=state["report_language"],
        )
        summary = synthesis.summary
        recommendation = synthesis.recommendation
    else:
        summary = (
            f"Media authenticity: {final_assessment.media_authenticity}. "
            f"Context accuracy: {final_assessment.context_accuracy}. "
            f"Claim accuracy: {final_assessment.claim_accuracy}."
        )
        recommendation = (
            "Do not forward this media as verified information until both its original "
            "context and accompanying claims are confirmed by reliable sources."
        )

    return {
        "final_assessment": final_assessment.model_dump(),
        "summary": summary,
        "recommendation": recommendation,
    }


def build_media_graph():
    graph = StateGraph(MediaInvestigationState)
    graph.add_node("media_extraction", _media_extraction_node)
    graph.add_node("authenticity_assessment", _authenticity_node)
    graph.add_node("claim_and_context", _claim_and_context_node)
    graph.add_node("final_report", _final_report_node)

    graph.add_edge(START, "media_extraction")
    graph.add_edge("media_extraction", "authenticity_assessment")
    graph.add_edge("authenticity_assessment", "claim_and_context")
    graph.add_edge("claim_and_context", "final_report")
    graph.add_edge("final_report", END)
    return graph.compile()


media_investigation_graph = build_media_graph()


def run_media_investigation_workflow(
    *,
    investigation_id: str,
    media_type: str,
    file_path: Path,
    mime_type: str,
    work_dir: Path,
    accompanying_message: str,
    report_language: str,
    stage_callback: Optional[Callable[[str], None]] = None,
) -> MediaInvestigationState:
    return media_investigation_graph.invoke(
        {
            "investigation_id": investigation_id,
            "media_type": media_type,
            "file_path": str(file_path),
            "mime_type": mime_type,
            "work_dir": str(work_dir),
            "accompanying_message": accompanying_message,
            "report_language": report_language,
            "stage_callback": stage_callback,
        }
    )
