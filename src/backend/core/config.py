"""Configuración tipada de la aplicación mediante variables de entorno."""

from functools import lru_cache

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Parámetros globales del backend FastAPI."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Pizzeria & Sandwicheria API"
    app_env: str = "development"
    debug: bool = False

    database_url: str = "sqlite:///./pizzeria_dev.db"

    jwt_secret_key: str = Field(
        default="dev-only-secret-change-in-production-min-32",
        min_length=32,
    )
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720

    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    reservation_duration_minutes: int = 90
    reservation_cancel_min_minutes: int = 60

    @property
    def cors_origins_list(self) -> list[str]:
        """Retorna la lista limpia de orígenes CORS permitidos."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @model_validator(mode="after")
    def validate_production_secret(self) -> "Settings":
        """Impide arrancar en producción usando la clave JWT por defecto."""
        if self.app_env == "production" and "dev-only" in self.jwt_secret_key:
            raise ValueError("JWT_SECRET_KEY debe configurarse explícitamente en producción.")
        return self


@lru_cache
def get_settings() -> Settings:
    """Devuelve instancia cacheada de configuración."""
    return Settings()
