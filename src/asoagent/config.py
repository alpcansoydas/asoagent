from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    llm_provider: str = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_temperature: float = 0.2

    openai_api_key: str | None = None
    tavily_api_key: str | None = None

    asoagent_data_dir: Path = Path("./data")
    asoagent_default_country: str = "us"


@lru_cache
def get_settings() -> Settings:
    return Settings()
