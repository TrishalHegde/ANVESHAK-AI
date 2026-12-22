from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, TypedDict


class InvestigationState(TypedDict, total=False):
    """Single LangGraph investigation state (TRD Section 5)."""

    investigation_id: str
    original_message: str
    report_language: str
    role: str
    category: str
    report_schema_version: str
    domain_analysis: Optional[Dict[str, Any]]
    risk_classification: Optional[str]

    # Stage 1: Message Interpreter
    detected_language: str
    interpretation: Dict[str, Any]

    # Parallel Branch A: Linguistic analysis (kept strictly separate from verdicts)
    linguistic_analysis: Dict[str, Any]

    # Parallel Branch B: Statement extraction & classification
    extracted_statements: List[Dict[str, Any]]
    attribution_claims: List[Dict[str, Any]]
    factual_claims: List[Dict[str, Any]]
    non_factual_statements: List[Dict[str, Any]]

    # Research & extraction
    search_results_by_stmt: Dict[str, List[Dict[str, Any]]]
    articles_by_stmt: Dict[str, List[Dict[str, Any]]]
    search_warnings_by_stmt: Dict[str, List[str]]

    # Evaluated findings
    evaluated_statements: List[Dict[str, Any]]

    # Final report
    overall_verdict: str
    summary: str
    recommendation: str
    sources: List[Dict[str, Any]]

    # Traceability
    model_name: str
    prompt_version: str
    warnings: List[str]
    stage_callback: Optional[Callable[[str], None]]
