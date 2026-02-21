"""
Configuration settings for the LinkedIn Profile Optimizer.
Loads environment variables from .env file.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    google_api_key: str = ""
    model_name: str = "gemini-2.0-flash"
    app_name: str = "LinkedIn Profile Optimizer"
    debug: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        protected_namespaces = ("settings_",)


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance."""
    return Settings()
