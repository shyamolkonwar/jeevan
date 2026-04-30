from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Offline Clinical Triage API"
    app_env: str = "development"
    allow_model_inference: bool = True
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "gemma4:4b"
    sqlite_path: str = "./data/triage.db"
    request_timeout_seconds: int = 60
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
        ]
    )

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


@lru_cache
def get_settings() -> Settings:
    return Settings()
