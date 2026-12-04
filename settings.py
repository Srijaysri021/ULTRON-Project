from functools import cache
from pathlib import Path

from pydantic import AnyHttpUrl, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    QDRANT_URL: AnyHttpUrl
    QDRANT_API_KEY: SecretStr | None = None
    COLLECTION_NAME: str = "jarvis-streamlit"
    GOOGLE_API_KEY: SecretStr | None = None
    GEMINI_MODEL: str = "gemini-3.5-flash-lite"
    APP_PASSWORD: SecretStr | None = None

    model_config = SettingsConfigDict(
        env_file=Path(__file__).with_name(".env"),
        env_file_encoding="utf-8",
        extra="ignore",
        hide_input_in_errors=True,
    )


@cache
def get_settings() -> Settings:
    return Settings()
