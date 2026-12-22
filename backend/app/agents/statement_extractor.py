from __future__ import annotations

from app.core.prompts import STATEMENT_EXTRACTOR_SYSTEM, language_label
from app.schemas.statement import StatementExtractionOutput
from app.services.groq_service import groq_service


def run_statement_extractor(
    message: str,
    detected_language: str,
    report_language: str,
) -> StatementExtractionOutput:
    user_prompt = (
        f"Detected message language: {detected_language}\n"
        f"Preferred report language: {language_label(report_language)} ({report_language})\n\n"
        f"Original message:\n\"\"\"\n{message}\n\"\"\"\n\n"
        "Extract individual atomic statements and classify each as ATTRIBUTION_CLAIM, "
        "FACTUAL_CLAIM, OPINION, MIXED, PREDICTION, INSTRUCTION, or QUESTION. "
        "Assign sequential IDs S1, S2, S3, ... Split mixed sentences into separate atomic statements."
    )
    result = groq_service.generate_structured(
        system_prompt=STATEMENT_EXTRACTOR_SYSTEM,
        user_prompt=user_prompt,
        schema=StatementExtractionOutput,
        temperature=0.1,
    )
    # Normalize sequential IDs
    for idx, stmt in enumerate(result.statements, start=1):
        if not stmt.id:
            stmt.id = f"S{idx}"
    return result
