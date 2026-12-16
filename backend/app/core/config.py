"""Configuration settings for Nexus Backend."""

from functools import lru_cache
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, model_validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # App
    APP_NAME: str = "Nexus Affiliate Commerce AI"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"

    # API
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./nexus.db"
    DATABASE_ECHO: bool = False

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # Pey/CoDi
    PEY_API_KEY: Optional[str] = None
    PEY_API_SECRET: Optional[str] = None
    PEY_MERCHANT_ID: Optional[str] = None
    PEY_SANDBOX: bool = True
    PEY_BASE_URL: str = "https://api.sandbox.pey.mx"
    PEY_WEBHOOK_SECRET: Optional[str] = None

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
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_DEFAULT_MODEL: str = "qwen3.5:4b"

    # CVA/Obsidian
    CVA_VAULT_PATH: Optional[str] = None

    @model_validator(mode="after")
    def _validate_production_secrets(self) -> "Settings":
        """Rechaza el arranque en producción con secretos predeterminados/inseguros."""
        if self.ENVIRONMENT == "production":
            default_secret = "dev-secret-key-change-in-production"
            if self.SECRET_KEY == default_secret:
                raise ValueError(
                    "SECRET_KEY no puede ser el valor predeterminado de desarrollo "
                    "en entorno de producción. Configura una SECRET_KEY segura."
                )
        return self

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