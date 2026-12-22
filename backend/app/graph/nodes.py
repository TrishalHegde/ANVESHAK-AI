from __future__ import annotations

import logging
from typing import Any, Dict, List

from app.agents.attribution_verifier import run_attribution_verifier
from app.agents.evidence_evaluator import run_evidence_evaluator
from app.agents.linguistic_analyzer import run_linguistic_analyzer
from app.agents.message_interpreter import run_message_interpreter
from app.agents.research_agent import generate_search_queries
from app.agents.statement_extractor import run_statement_extractor
from app.agents.verdict_generator import compute_overall_verdict, synthesize_final_report
from app.core.config import get_settings
from app.graph.state import InvestigationState
from app.services.article_service import article_service
from app.services.citation_service import build_citations_from_articles, deduplicate_sources
from app.services.groq_service import groq_service
from app.services.search_service import search_service

logger = logging.getLogger(__name__)


def _notify_stage(state: InvestigationState, stage: str) -> None:
    callback = state.get("stage_callback")
    if callback:
        try:
            callback(stage)
        except Exception:
            pass


def message_interpreter_node(state: InvestigationState) -> Dict[str, Any]:
    _notify_stage(state, "interpreting_message")
    interp = run_message_interpreter(
        message=state["original_message"],
        report_language=state["report_language"],
    )
    return {
        "detected_language": interp.language or "en",
        "interpretation": interp.model_dump(),
        "model_name": groq_service.model_name,
        "prompt_version": groq_service.prompt_version,
    }


def linguistic_analyzer_node(state: InvestigationState) -> Dict[str, Any]:
    """Runs strictly independent linguistic analysis (never passed into verdict logic)."""
    _notify_stage(state, "analyzing_language_and_tone")
    try:
        output = run_linguistic_analyzer(
            message=state["original_message"],
            report_language=state["report_language"],
        )
        return {
            "linguistic_analysis": {
                "critical_phrases": [s.model_dump() for s in output.signals],
                "emotion_analysis": [e.model_dump() for e in output.emotions],
                "behavioural_patterns": [p.model_dump() for p in output.patterns],
            }
        }
    except Exception as exc:
        logger.warning("Linguistic analyzer fallback: %s", exc)
        return {
            "linguistic_analysis": {
                "critical_phrases": [],
                "emotion_analysis": [],
                "behavioural_patterns": [],
            }
        }


def statement_extractor_node(state: InvestigationState) -> Dict[str, Any]:
    _notify_stage(state, "extracting_statements")
    detected_lang = state.get("detected_language") or "en"
    output = run_statement_extractor(
        message=state["original_message"],
        detected_language=detected_lang,
        report_language=state["report_language"],
    )
    return {"extracted_statements": [s.model_dump() for s in output.statements]}


def statement_classifier_node(state: InvestigationState) -> Dict[str, Any]:
    """Join parallel branches and route statements by type."""
    _notify_stage(state, "classifying_statements")
    statements = state.get("extracted_statements") or []
    attribution_claims: List[Dict[str, Any]] = []
    factual_claims: List[Dict[str, Any]] = []
    non_factual_statements: List[Dict[str, Any]] = []

    for stmt in statements:
        stmt_type = stmt.get("type", "FACTUAL_CLAIM")
        if stmt_type == "ATTRIBUTION_CLAIM":
            attribution_claims.append(stmt)
        elif stmt_type in ("FACTUAL_CLAIM", "MIXED"):
            factual_claims.append(stmt)
        else:
            non_factual_statements.append(stmt)

    return {
        "attribution_claims": attribution_claims,
        "factual_claims": factual_claims,
        "non_factual_statements": non_factual_statements,
    }


def attribution_researcher_node(state: InvestigationState) -> Dict[str, Any]:
    """Search & verify whether attributed statements were genuinely made."""
    attr_claims = state.get("attribution_claims") or []
    if not attr_claims:
        return {}

    _notify_stage(state, "verifying_attributions")
    detected_lang = state.get("detected_language") or "en"
    search_map = dict(state.get("search_results_by_stmt") or {})
    warning_map = dict(state.get("search_warnings_by_stmt") or {})

    for stmt in attr_claims:
        stmt_id = stmt["id"]
        queries = generate_search_queries(
            statement_text=stmt["text"],
            statement_type="ATTRIBUTION_CLAIM",
            detected_language=detected_lang,
            attributed_entity=stmt.get("attributed_entity"),
        )
        results, warnings = search_service.search_queries(
            queries, role_id=state.get("role", "general")
        )
        search_map[stmt_id] = results
        warning_map[stmt_id] = warnings

    return {
        "search_results_by_stmt": search_map,
        "search_warnings_by_stmt": warning_map,
    }


def claim_researcher_node(state: InvestigationState) -> Dict[str, Any]:
    """Search authoritative sources for independently verifiable factual claims."""
    factual_claims = state.get("factual_claims") or []
    if not factual_claims:
        return {}

    _notify_stage(state, "researching_claims")
    detected_lang = state.get("detected_language") or "en"
    search_map = dict(state.get("search_results_by_stmt") or {})
    warning_map = dict(state.get("search_warnings_by_stmt") or {})

    for stmt in factual_claims:
        stmt_id = stmt["id"]
        queries = generate_search_queries(
            statement_text=stmt["text"],
            statement_type=stmt.get("type", "FACTUAL_CLAIM"),
            detected_language=detected_lang,
        )
        results, warnings = search_service.search_queries(
            queries, role_id=state.get("role", "general")
        )
        search_map[stmt_id] = results
        warning_map[stmt_id] = warnings

    return {
        "search_results_by_stmt": search_map,
        "search_warnings_by_stmt": warning_map,
    }


def article_extractor_node(state: InvestigationState) -> Dict[str, Any]:
    """Safely retrieve full article text for top ranked candidate sources."""
    _notify_stage(state, "extracting_articles")
    settings = get_settings()
    search_map = state.get("search_results_by_stmt") or {}
    articles_by_stmt: Dict[str, List[Dict[str, Any]]] = {}

    for stmt_id, results in search_map.items():
        extracted_list: List[Dict[str, Any]] = []
        for item in results[: settings.max_articles_per_claim]:
            fetched = article_service.fetch_article(
                url=item["url"],
                fallback_snippet=item.get("snippet", ""),
            )
            extracted_list.append(
                {
                    "title": fetched.get("title") or item.get("title") or item.get("publisher"),
                    "url": item["url"],
                    "publisher": item.get("publisher"),
                    "publication_date": fetched.get("publication_date") or item.get("publication_date"),
                    "source_type": item.get("source_type", "web_source"),
                    "snippet": item.get("snippet", ""),
                    "extracted_text": fetched.get("text") or item.get("snippet", ""),
                    "excerpt": (fetched.get("text") or item.get("snippet", ""))[:420],
                    "extraction_limited": bool(fetched.get("extraction_limited", False)),
                }
            )
        articles_by_stmt[stmt_id] = extracted_list

    return {"articles_by_stmt": articles_by_stmt}


def evidence_evaluator_node(state: InvestigationState) -> Dict[str, Any]:
    """Evaluate attribution claims and factual claims strictly against retrieved evidence."""
    _notify_stage(state, "evaluating_evidence")
    report_lang = state["report_language"]
    articles_map = state.get("articles_by_stmt") or {}
    warnings_map = state.get("search_warnings_by_stmt") or {}

    evaluated: List[Dict[str, Any]] = []

    # 1. Attribution claims
    for stmt in state.get("attribution_claims") or []:
        stmt_id = stmt["id"]
        articles = articles_map.get(stmt_id, [])
        attr_eval = run_attribution_verifier(
            statement_text=stmt["text"],
            attributed_entity=stmt.get("attributed_entity"),
            alleged_quote=stmt.get("alleged_quote"),
            articles=articles,
            report_language=report_lang,
        )
        verdict_map = {
            "VERIFIED": "TRUE",
            "PARTIALLY_VERIFIED": "PARTIALLY_TRUE",
            "MISATTRIBUTED": "FALSE",
            "NOT_VERIFIED": "UNVERIFIED",
            "UNVERIFIED": "UNVERIFIED",
        }
        citations = build_citations_from_articles(
            articles,
            attr_eval.supporting_urls,
            attr_eval.contradicting_urls,
        )
        evaluated.append(
            {
                "statement_code": stmt_id,
                "statement_text": stmt["text"],
                "statement_type": "ATTRIBUTION_CLAIM",
                "attributed_entity": stmt.get("attributed_entity"),
                "attribution_status": attr_eval.attribution_status,
                "verdict": verdict_map.get(attr_eval.attribution_status, "UNVERIFIED"),
                "explanation": attr_eval.explanation,
                "evidence_status": (
                    "supports"
                    if attr_eval.attribution_status == "VERIFIED"
                    else "contradicts"
                    if attr_eval.attribution_status == "MISATTRIBUTED"
                    else "no_evidence"
                ),
                "evidence": [c.model_dump() for c in citations],
            }
        )

    # 2. Factual claims (and any unsplit mixed claims)
    for stmt in state.get("factual_claims") or []:
        stmt_id = stmt["id"]
        articles = articles_map.get(stmt_id, [])
        stmt_warnings = warnings_map.get(stmt_id, [])
        ev_eval = run_evidence_evaluator(
            claim_text=stmt["text"],
            articles=articles,
            report_language=report_lang,
            search_warnings=stmt_warnings,
        )
        citations = build_citations_from_articles(
            articles,
            ev_eval.supporting_urls,
            ev_eval.contradicting_urls,
        )
        evaluated.append(
            {
                "statement_code": stmt_id,
                "statement_text": stmt["text"],
                "statement_type": stmt.get("type", "FACTUAL_CLAIM"),
                "attributed_entity": stmt.get("attributed_entity"),
                "attribution_status": None,
                "verdict": ev_eval.verdict,
                "explanation": ev_eval.explanation,
                "evidence_status": ev_eval.evidence_status,
                "evidence": [c.model_dump() for c in citations],
            }
        )

    # 3. Non-factual statements (skip factual verification as specified in TRD)
    for stmt in state.get("non_factual_statements") or []:
        stmt_type = stmt.get("type", "OPINION")
        verdict = "OPINION" if stmt_type == "OPINION" else None
        explanation = (
            "This is a subjective opinion rather than an objectively verifiable fact, "
            "so it is not assigned a true/false verdict."
            if stmt_type == "OPINION"
            else f"Classified as {stmt_type}; skipped factual verification."
        )
        evaluated.append(
            {
                "statement_code": stmt["id"],
                "statement_text": stmt["text"],
                "statement_type": stmt_type,
                "attributed_entity": None,
                "attribution_status": None,
                "verdict": verdict,
                "explanation": explanation,
                "evidence_status": None,
                "evidence": [],
            }
        )

    return {"evaluated_statements": evaluated}


def verdict_generator_node(state: InvestigationState) -> Dict[str, Any]:
    _notify_stage(state, "generating_verdict")
    evaluated = state.get("evaluated_statements") or []
    overall = compute_overall_verdict(evaluated)

    # Dispatch ONLY the specialized analyzer relevant to the selected role
    from app.agents.domain_analyzers import run_domain_analysis
    from app.core.roles import resolve_role

    role_cfg = resolve_role(state.get("role", "general"))
    category = state.get("category") or role_cfg.default_category
    domain_result = run_domain_analysis(
        role_id=role_cfg.id,
        category=category,
        message=state["original_message"],
        overall_verdict=overall,
    )
    risk = domain_result.get("risk_classification") if domain_result else None

    return {
        "overall_verdict": overall,
        "domain_analysis": domain_result,
        "risk_classification": risk,
        "report_schema_version": role_cfg.report_schema_version,
    }


def report_generator_node(state: InvestigationState) -> Dict[str, Any]:
    _notify_stage(state, "generating_report")
    evaluated = state.get("evaluated_statements") or []
    overall = state.get("overall_verdict") or "UNVERIFIED"

    synthesis = synthesize_final_report(
        original_message=state["original_message"],
        overall_verdict=overall,
        evaluated_statements=evaluated,
        report_language=state["report_language"],
    )

    from app.schemas.evidence import EvidenceItem

    all_evidence: List[EvidenceItem] = []
    for stmt in evaluated:
        for ev in stmt.get("evidence") or []:
            all_evidence.append(EvidenceItem.model_validate(ev))

    unique_sources = [s.model_dump() for s in deduplicate_sources(all_evidence)]

    return {
        "summary": synthesis.summary,
        "recommendation": synthesis.recommendation,
        "sources": unique_sources,
    }
