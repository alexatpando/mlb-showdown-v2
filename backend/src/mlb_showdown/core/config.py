"""
Application configuration management.
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "MLB Showdown"
    app_version: str = "0.1.0"
    debug: bool = Field(default=True, alias="DEBUG")
    environment: str = Field(default="development", alias="ENV")

    # API
    api_prefix: str = "/api"
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    # Authentication
    secret_key: str = Field(
        default="your-secret-key-here-change-in-production",
        alias="SECRET_KEY",
    )

    # Database
    database_url: PostgresDsn = Field(
        default="postgresql://postgres:postgres@localhost:5432/mlb_showdown",
        alias="DATABASE_URL",
    )
    database_pool_size: int = 5
    database_max_overflow: int = 10

    # Cache
    cache_enabled: bool = True
    cache_ttl: int = 3600  # 1 hour in seconds
    card_image_cache_dir: str = "cache/card_images"

    # Card Generation
    enable_card_generation: bool = True
    default_card_set: str = "2001"
    
    # Static Files
    static_files_dir: str = "static"
    card_templates_dir: str = "static/card_templates"
    team_logos_dir: str = "static/team_logos"
    
    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

    @property
    def database_url_str(self) -> str:
        """Get database URL as string."""
        return str(self.database_url)


@lru_cache
def get_settings() -> Settings:
    """
    Get cached application settings.
    
    Returns:
        Settings: Application settings instance
    """
    return Settings()


# Convenience export
settings = get_settings()

