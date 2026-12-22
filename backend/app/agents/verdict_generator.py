from __future__ import annotations

import json
from typing import Any, Dict, List

from app.core.prompts import VERDICT_SYNTHESIS_SYSTEM, language_label
from app.schemas.statement import FinalSynthesisOutput
from app.services.groq_service import groq_service


def compute_overall_verdict(evaluated_statements: List[Dict[str, Any]]) -> str:
    """Deterministically compute message-level verdict from individual statement verdicts."""
    if not evaluated_statements:
        return "UNVERIFIED"

    factual_verdicts: List[str] = []
    opinion_count = 0

    for stmt in evaluated_statements:
        stmt_type = stmt.get("statement_type", "")
        verdict = stmt.get("verdict")
        if stmt_type == "OPINION" or verdict == "OPINION":
            opinion_count += 1
        elif stmt_type in ("FACTUAL_CLAIM", "ATTRIBUTION_CLAIM", "MIXED") and verdict:
            factual_verdicts.append(verdict)

    if not factual_verdicts:
        if opinion_count > 0:
            return "OPINION"
        return "UNVERIFIED"

    unique = set(factual_verdicts)
    if len(unique) == 1:
        return factual_verdicts[0]

    # Multiple differing factual findings -> MIXED (TRD Module 10)
    if {"TRUE", "FALSE"}.issubset(unique) or len(unique) >= 2:
        if "UNVERIFIED" in unique and len(unique) == 2:
            other = (unique - {"UNVERIFIED"}).pop()
            if other == "TRUE":
                return "PARTIALLY_TRUE"
            if other == "FALSE":
                return "FALSE"
        return "MIXED"

    return "UNVERIFIED"


def synthesize_final_report(
    original_message: str,
    overall_verdict: str,
    evaluated_statements: List[Dict[str, Any]],
    report_language: str,
) -> FinalSynthesisOutput:
    compact_findings = [
        {
            "id": s.get("statement_code"),
            "statement": s.get("statement_text"),
            "type": s.get("statement_type"),
            "attribution_status": s.get("attribution_status"),
            "verdict": s.get("verdict"),
            "explanation": s.get("explanation"),
        }
        for s in evaluated_statements
    ]
    user_prompt = (
        f"Preferred report language: {language_label(report_language)} ({report_language})\n\n"
        f"Original message:\n\"\"\"\n{original_message}\n\"\"\"\n\n"
        f"Computed overall verdict (DO NOT change): {overall_verdict}\n\n"
        f"Evaluated statement findings:\n{json.dumps(compact_findings, ensure_ascii=False, indent=2)}\n\n"
        "Generate:\n"
        "1. `summary`: A clear, simple 2-4 sentence explanation of the investigation findings.\n"
        "2. `recommendation`: A short practical recommendation telling the user whether this message "
        "should be forwarded as verified information."
    )
    try:
        return groq_service.generate_structured(
            system_prompt=VERDICT_SYNTHESIS_SYSTEM,
            user_prompt=user_prompt,
            schema=FinalSynthesisOutput,
            temperature=0.1,
        )
    except Exception:
        return FinalSynthesisOutput(
            summary=f"Overall assessment: {overall_verdict}. Review the individual statement findings and sources below.",
            recommendation=(
                "Do not forward this message as verified information until claims are confirmed by official sources."
                if overall_verdict != "TRUE"
                else "The factual claims checked were supported by the cited sources."
            ),
        )
