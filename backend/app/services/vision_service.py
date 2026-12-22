from __future__ import annotations

import base64
import json
import logging
from pathlib import Path

from app.core.config import get_settings
from app.schemas.media import VisualObservation

logger = logging.getLogger(__name__)

_VISION_SYSTEM = """You are the Visual Observation module of ANVESHAK AI.
Describe ONLY objectively observable visual details in the image.

STRICT RULES:
- Do NOT infer a person's identity from appearance alone.
- Do NOT infer intentions, guilt, or the cause of an emotional expression (e.g., do NOT say why someone is crying or assume they are at a funeral unless a visible sign explicitly states it).
- Do NOT decide whether the image is authentic, fake, or AI-generated.
- Separate observable facts (objects, visible text, buildings, vehicles, lighting, expressions) from interpretation.
- Return ONLY valid JSON with keys: observable_description, objects, visible_text, landmarks_or_setting."""


class VisionService:
    """Configurable vision-capable LLM wrapper (e.g., Groq vision model).

    Never fabricates visual analysis when GROQ_VISION_MODEL is not configured.
    """

    def analyze_image(self, image_path: Path, mime_type: str = "image/jpeg") -> VisualObservation:
        settings = get_settings()
        model = settings.groq_vision_model.strip()

        if not settings.groq_configured or not model:
            return VisualObservation(
                status="unavailable",
                provider=model or None,
                limitations=(
                    "No vision-capable model is configured. Set GROQ_VISION_MODEL in backend/.env "
                    "to a vision-capable Groq model to enable visual scene observation."
                ),
            )

        try:
            from groq import Groq

            encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
            client = Groq(api_key=settings.groq_api_key.strip())
            completion = client.chat.completions.create(
                model=model,
                temperature=0.0,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": _VISION_SYSTEM},
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "List strictly observable visual details as JSON.",
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:{mime_type};base64,{encoded}"
                                },
                            },
                        ],
                    },
                ],
            )
            content = completion.choices[0].message.content or "{}"
            data = json.loads(content)
            return VisualObservation(
                status="completed",
                provider=model,
                observable_description=str(data.get("observable_description", "")).strip(),
                objects=[str(x) for x in (data.get("objects") or [])],
                visible_text=[str(x) for x in (data.get("visible_text") or [])],
                landmarks_or_setting=[str(x) for x in (data.get("landmarks_or_setting") or [])],
                limitations="Automated visual observation only; does not verify identity, intent, or authenticity.",
            )
        except Exception as exc:
            logger.warning("Vision analysis failed: %s", exc)
            return VisualObservation(
                status="error",
                provider=model,
                limitations=f"Vision analysis failed: {exc}",
            )


vision_service = VisionService()
