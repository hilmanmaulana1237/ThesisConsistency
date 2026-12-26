from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env", override=False)


class Settings(BaseSettings):
    """Centralized configuration for Thesis Consistency Checker loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    gemini_chat_model: str = Field(
        default="",
        alias="GEMINI_CHAT_MODEL",
    )
    gemini_model_legacy: str = Field(
        default="",
        alias="GEMINI_MODEL",
    )
    embedding_model: str = Field(
        default="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
        alias="EMBEDDING_MODEL",
    )

    database_url: str = Field(
        default=f"sqlite:///{(BASE_DIR / 'data' / 'thesis_consistency.db').as_posix()}",
        alias="DATABASE_URL",
    )
    chroma_persist_dir: Path = Field(
        default=BASE_DIR / "data" / "chroma",
        alias="CHROMA_PERSIST_DIR",
    )
    upload_dir: Path = Field(
        default=BASE_DIR / "data" / "uploads",
        alias="UPLOAD_DIR",
    )
    demo_dir: Path = Field(
        default=BASE_DIR / "data" / "demo",
        alias="DEMO_DIR",
    )
    report_dir: Path = Field(
        default=BASE_DIR / "reports",
        alias="REPORT_DIR",
    )

    api_host: str = Field(default="127.0.0.1", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")
    llm_timeout_seconds: float = Field(default=45.0, alias="LLM_TIMEOUT_SECONDS")
    llm_max_retries: int = Field(default=2, alias="LLM_MAX_RETRIES")

    @property
    def active_gemini_model(self) -> str:
        """Resolve active Gemini model from GEMINI_CHAT_MODEL or GEMINI_MODEL."""
        for candidate in (
            self.gemini_chat_model,
            self.gemini_model_legacy,
            os.getenv("GEMINI_CHAT_MODEL", ""),
            os.getenv("GEMINI_MODEL", ""),
        ):
            if candidate and candidate.strip():
                return candidate.strip()
        return "gemini-3.5-flash-lite"

    def ensure_directories(self) -> None:
        """Ensure local storage directories exist before runtime operations."""
        (BASE_DIR / "data").mkdir(parents=True, exist_ok=True)
        self.chroma_persist_dir.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.demo_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir.mkdir(parents=True, exist_ok=True)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    settings = Settings()
    settings.ensure_directories()
    return settings
