"""
config.py — Application settings (loaded from .env)
"""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App
    app_name: str = "StyleAI"
    app_version: str = "1.0.0"
    app_env: str = "development"
    secret_key: str = "change-me-to-a-random-secret-key-32-chars"
    debug: bool = True

    # Database
    database_url: str = "sqlite+aiosqlite:///./styleai.db"

    # CORS
    cors_origins: list[str] = ["*"]

    # File uploads
    max_upload_size_mb: int = 10
    upload_dir: Path = Path("./uploads")

    # JWT
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7   # 1 week

    # Vision pipeline
    face_detection_confidence: float = 0.5
    pose_detection_confidence: float = 0.5
    kmeans_clusters: int = 3

    # Optional external API
    serpapi_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()
