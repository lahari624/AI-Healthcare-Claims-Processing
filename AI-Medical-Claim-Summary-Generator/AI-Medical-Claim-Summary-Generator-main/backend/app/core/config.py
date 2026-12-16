"""
Application configuration. Everything is sourced from environment
variables / a .env file — nothing is hardcoded. See .env.example.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", case_sensitive=True, extra="ignore"
    )

    APP_NAME: str = "ClaimScan AI"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = False

    BACKEND_CORS_ORIGINS: List[str] = Field(
        default_factory=lambda: ["http://localhost:5173", "http://localhost:80"]
    )

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def _parse_cors(cls, v):
        if isinstance(v, str):
            v = v.strip()
            if v.startswith("["):
                return json.loads(v)
            return [o.strip() for o in v.split(",") if o.strip()]
        return v

    DATABASE_URL: str = "sqlite+aiosqlite:///./storage/claimscan.db"

    UPLOAD_DIR: str = "./storage/uploads"
    REPORT_OUTPUT_DIR: str = "./storage/reports"
    MAX_UPLOAD_SIZE_MB: int = 25
    ALLOWED_UPLOAD_EXTENSIONS: List[str] = Field(
        default_factory=lambda: [".pdf", ".png", ".jpg", ".jpeg", ".tiff", ".bmp", ".webp"]
    )

    OCR_ENGINE: str = "paddle"
    USE_PADDLE_OCR: bool = True
    TESSERACT_CMD: str = "/usr/bin/tesseract"
    OCR_LANGUAGE: str = "en"

    # GEMINI_API_KEY: str = ""
    # GEMINI_MODEL: str = "gemini-2.5-flash"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_TEMPERATURE: float = 0.2
    GROQ_MAX_OUTPUT_TOKENS: int = 4096


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
