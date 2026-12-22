from __future__ import annotations

import json
import logging
import re
from typing import Type, TypeVar

from groq import APIConnectionError, APIStatusError, Groq, RateLimitError
from pydantic import BaseModel, ValidationError
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from app.core.config import get_settings

logger = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class GroqServiceError(RuntimeError):
    """Raised when Groq inference fails or is not configured."""


def _extract_json_block(text: str) -> str:
    """Safely extract JSON object from model text even if wrapped in code fences."""
    cleaned = text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        return fence_match.group(1)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


class GroqService:
    """Wrapper around Groq API with structured Pydantic validation & retry logic."""

    def __init__(self) -> None:
        self.settings = get_settings()
        self._client: Groq | None = None

    @property
    def model_name(self) -> str:
        return self.settings.groq_model

    @property
    def prompt_version(self) -> str:
        return self.settings.prompt_version

    def _get_client(self) -> Groq:
        if not self.settings.groq_configured:
            raise GroqServiceError(
                "GROQ_API_KEY is not configured. Add it to backend/.env and restart the server."
            )
        if self._client is None:
            self._client = Groq(api_key=self.settings.groq_api_key.strip())
        return self._client

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=8),
        retry=retry_if_exception_type((RateLimitError, APIConnectionError, APIStatusError)),
    )
    def _call_chat_json(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        client = self._get_client()
        completion = client.chat.completions.create(
            model=self.model_name,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = completion.choices[0].message.content if completion.choices else ""
        if not content:
            raise GroqServiceError("Groq returned an empty response.")
        return content

    def generate_structured(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        schema: Type[T],
        temperature: float = 0.1,
    ) -> T:
        """Call Groq in JSON mode and validate the response against a Pydantic schema."""
        schema_hint = json.dumps(schema.model_json_schema(), ensure_ascii=False)
        enriched_user_prompt = (
            f"{user_prompt}\n\n"
            f"Respond ONLY with a single valid JSON object matching this JSON Schema:\n{schema_hint}"
        )

        last_error: Exception | None = None
        for attempt in range(1, self.settings.max_llm_retries + 1):
            try:
                raw_text = self._call_chat_json(system_prompt, enriched_user_prompt, temperature)
                json_text = _extract_json_block(raw_text)
                parsed = json.loads(json_text)
                return schema.model_validate(parsed)
            except (json.JSONDecodeError, ValidationError) as exc:
                last_error = exc
                logger.warning(
                    "Structured output validation failed (attempt %s/%s, model=%s): %s",
                    attempt,
                    self.settings.max_llm_retries,
                    self.model_name,
                    exc,
                )
                enriched_user_prompt = (
                    f"{user_prompt}\n\n"
                    f"Your previous output failed validation: {exc}\n"
                    f"Return ONLY valid JSON strictly matching this schema:\n{schema_hint}"
                )
            except GroqServiceError:
                raise
            except Exception as exc:
                last_error = exc
                logger.error("Groq API error (model=%s): %s", self.model_name, exc)
                raise GroqServiceError(f"Groq API call failed: {exc}") from exc

        raise GroqServiceError(
            f"Failed to obtain valid structured output after {self.settings.max_llm_retries} attempts: {last_error}"
        )


groq_service = GroqService()
