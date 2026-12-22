from __future__ import annotations

from app.core.prompts import MESSAGE_INTERPRETER_SYSTEM, language_label
from app.schemas.message import MessageInterpretation
from app.services.groq_service import groq_service


def run_message_interpreter(message: str, report_language: str) -> MessageInterpretation:
    user_prompt = (
        f"Preferred report language: {language_label(report_language)} ({report_language})\n\n"
        f"Original message:\n\"\"\"\n{message}\n\"\"\"\n\n"
        "Detect the message language, identify the subject, named entities, dates/locations, "
        "message type, and provide a neutral summary in the preferred report language."
    )
    return groq_service.generate_structured(
        system_prompt=MESSAGE_INTERPRETER_SYSTEM,
        user_prompt=user_prompt,
        schema=MessageInterpretation,
        temperature=0.1,
    )
