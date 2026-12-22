from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables and backend/.env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # AI / LLM Configuration
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    prompt_version: str = "1.0.0"

    # External Search Configuration
    tavily_api_key: str = ""

    # Database Configuration (defaults to local SQLite if unset)
    database_url: str = ""

    # API & Security
    allowed_origins: str = "http://localhost:3000"
    max_message_length: int = 5000
    environment: str = "development"

    # Research & Extraction Limits
    max_search_results: int = 5
    max_articles_per_claim: int = 3
    article_fetch_timeout_seconds: int = 12
    max_article_bytes: int = 2_000_000
    max_llm_retries: int = 3
    max_search_retries: int = 2

    # Multimodal Media Engine Configuration
    media_storage_dir: str = "./tmp_media"
    media_retention_hours: int = 24
    max_image_bytes: int = 15_000_000  # 15 MB
    max_video_bytes: int = 100_000_000  # 100 MB
    max_video_duration_seconds: int = 300  # 5 minutes
    video_frame_interval_seconds: int = 5
    max_video_frames: int = 12
    media_processing_timeout_seconds: int = 90
    media_upload_rate_limit_per_minute: int = 10

    # Configurable Multimodal Model Integrations
    groq_vision_model: str = ""
    groq_whisper_model: str = "whisper-large-v3-turbo"
    ocr_provider: str = "paddleocr"
    reverse_search_api_key: str = ""
    forensic_api_key: str = ""
    sightengine_api_user: str = ""
    sightengine_api_secret: str = ""

    @property
    def sightengine_configured(self) -> bool:
        secret = (self.sightengine_api_secret or self.forensic_api_key).strip()
        user = self.sightengine_api_user.strip()
        return bool(user and secret)

    @property
    def cors_origins(self) -> List[str]:
        origins = [o.strip() for o in self.allowed_origins.split(",") if o.strip()]
        return origins or ["http://localhost:3000"]

    @property
    def effective_database_url(self) -> str:
        url = self.database_url.strip()
        if not url:
            return "sqlite:///./anveshak.db"
        # Normalize legacy postgres:// URLs for SQLAlchemy + psycopg3
        if url.startswith("postgres://"):
            return url.replace("postgres://", "postgresql+psycopg://", 1)
        if url.startswith("postgresql://") and "+psycopg" not in url:
            return url.replace("postgresql://", "postgresql+psycopg://", 1)
        return url

    @property
    def is_sqlite(self) -> bool:
        return self.effective_database_url.startswith("sqlite")

    @property
    def groq_configured(self) -> bool:
        key = self.groq_api_key.strip()
        return bool(key and key != "your_groq_api_key_here")

    @property
    def tavily_configured(self) -> bool:
        key = self.tavily_api_key.strip()
        return bool(key and key != "your_tavily_api_key_here")


@lru_cache()
def get_settings() -> Settings:
    return Settings()
