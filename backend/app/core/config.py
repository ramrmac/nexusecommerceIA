"""Configuration settings for Nexus Backend."""

from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field

class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "Nexus Affiliate Commerce AI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "production"

    # API
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production-min-32-chars", min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database - D1 binding se inyecta via Workers, no via URL
    DATABASE_URL: str = "d1://nexus-db"  # Placeholder, no se usa directamente
    DATABASE_ECHO: bool = False

    # CORS
    CORS_ORIGINS: List[str] = ["https://nexusecommerceia.ramrmac.workers.dev"]

    # Pey/CoDi
    PEY_API_KEY: Optional[str] = None
    PEY_API_SECRET: Optional[str] = None
    PEY_MERCHANT_ID: Optional[str] = None
    PEY_SANDBOX: bool = False
    PEY_BASE_URL: str = "https://api.pey.mx"
    PEY_WEBHOOK_SECRET: Optional[str] = None
    PEY_WEBHOOK_PUBLIC_URL: str = ""

    # Affiliate Networks
    AWIN_API_TOKEN: Optional[str] = None
    AWIN_PUBLISHER_ID: Optional[str] = None
    AMAZON_ASSOCIATES_TAG: Optional[str] = None
    AMAZON_ACCESS_KEY: Optional[str] = None
    AMAZON_SECRET_KEY: Optional[str] = None

    # WhatsApp
    WHATSAPP_API_TOKEN: Optional[str] = None
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_VERIFY_TOKEN: Optional[str] = None

    # AI/ML
    OLLAMA_BASE_URL: str = ""  # No usado en Workers, se usa Workers AI
    OLLAMA_DEFAULT_MODEL: str = "@cf/meta/llama-3-8b-instruct"

    # CVA/Obsidian
    CVA_VAULT_PATH: Optional[str] = None

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "extra": "ignore",
    }


@lru_cache()
def get_settings() -> Settings:
    """Get settings instance."""
    return Settings()