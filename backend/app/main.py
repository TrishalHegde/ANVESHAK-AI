from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, investigation, media
from app.core.config import get_settings
from app.database.connection import init_db

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="ANVESHAK AI API",
    description="Multilingual AI-powered misinformation investigation platform.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(investigation.router, prefix="/api/v1", tags=["Investigations"])
app.include_router(media.router, prefix="/api/v1", tags=["Media Investigations"])


@app.get("/")
def root():
    return {
        "name": "ANVESHAK AI API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/v1/health",
    }
