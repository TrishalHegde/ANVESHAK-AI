from __future__ import annotations

from app.core.prompts import LINGUISTIC_ANALYZER_SYSTEM, language_label
from app.schemas.message import LinguisticAnalysisOutput
from app.services.groq_service import groq_service


def run_linguistic_analyzer(message: str, report_language: str) -> LinguisticAnalysisOutput:
    user_prompt = (
        f"Preferred report language: {language_label(report_language)} ({report_language})\n\n"
        f"Original message:\n\"\"\"\n{message}\n\"\"\"\n\n"
        "Identify:\n"
        "1. `signals`: suspicious/persuasive critical phrases (with exact phrase from message, category, severity, explanation).\n"
        "2. `emotions`: emotional tone expressed in the text (category, intensity, evidence phrase).\n"
        "3. `patterns`: behavioural persuasion patterns (type, evidence phrase, explanation).\n"
        "Remember: severity and emotion are communication indicators, NOT truth scores."
    )
    return groq_service.generate_structured(
        system_prompt=LINGUISTIC_ANALYZER_SYSTEM,
        user_prompt=user_prompt,
        schema=LinguisticAnalysisOutput,
        temperature=0.1,
    )
