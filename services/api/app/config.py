"""Application configuration loaded from environment variables and .env."""
from __future__ import annotations

import secrets
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parent.parent.parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ROOT_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    app_host: str = "127.0.0.1"
    app_port: int = 8000
    web_port: int = 5173
    database_url: str = f"sqlite:///{(ROOT_DIR / 'tlu_smartbook.db').as_posix()}"

    jwt_secret_key: str = Field(default_factory=lambda: secrets.token_urlsafe(48))
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720

    storage_root: str = str(ROOT_DIR / "storage")
    source_documents_root: str = str(ROOT_DIR / "source_documents")
    jobs_root: str = str(ROOT_DIR / "jobs")

    blender_executable: str = ""
    ffmpeg_executable: str = "ffmpeg"
    render_max_concurrent_jobs: int = 1
    musetalk_python: str = ""
    musetalk_root: str = ""
    musetalk_avatar_id: str = "tlu_avatar_v94_stream"

    ai_mode: str = "offline_curated"
    ai_base_url: str = ""
    ai_model: str = ""
    ai_api_key: str = ""

    @property
    def storage_path(self) -> Path:
        p = Path(self.storage_root)
        return p if p.is_absolute() else (ROOT_DIR / p).resolve()

    @property
    def source_documents_path(self) -> Path:
        p = Path(self.source_documents_root)
        return p if p.is_absolute() else (ROOT_DIR / p).resolve()

    @property
    def jobs_path(self) -> Path:
        p = Path(self.jobs_root)
        return p if p.is_absolute() else (ROOT_DIR / p).resolve()


settings = Settings()
