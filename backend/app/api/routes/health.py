from __future__ import annotations

from fastapi import APIRouter

from app.core.config import get_settings

router = APIRouter()


@router.get("/health")
def health_check():
    settings = get_settings()
    return {
        "status": "healthy",
        "groq_configured": settings.groq_configured,
        "tavily_configured": settings.tavily_configured,
        "database_mode": "sqlite-local" if settings.is_sqlite else "postgresql",
        "model": settings.groq_model,
        "prompt_version": settings.prompt_version,
    }
