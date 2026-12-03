"""Configuración central de la aplicación.

Los secretos se leen SIEMPRE de variables de entorno. El archivo `.env` es
local y está excluido de Git; en producción se configuran en el panel del
proveedor de hosting.
"""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Aplicación
    app_name: str = "API Partido Político"
    app_version: str = "1.0.0"
    environment: Literal["development", "test", "production"] = "development"
    debug: bool = False
    api_v1_prefix: str = "/api/v1"
    cors_origins: str = "*"

    # Base de datos. En local usa SQLite; en producción puede ser PostgreSQL.
    database_url: str = "sqlite+aiosqlite:///./partidos.db"
    database_echo: bool = False

    # Seguridad / JWT
    jwt_secret: str = Field(min_length=32)
    jwt_algorithm: str = "HS256"
    jwt_issuer: str = "partido-politico-api"
    jwt_audience: str = "partido-politico-client"
    access_token_expire_minutes: int = Field(default=120, ge=5, le=1440)

    # Administrador inicial (se crea solo si no existe)
    admin_email: str = "admin@example.com"
    admin_password: str = Field(min_length=8)
    admin_nombre: str = "Administrador General"

    # Datos de demostración para el video
    seed_demo: bool = True

    @field_validator("jwt_secret")
    @classmethod
    def jwt_secret_no_debil(cls, value: str) -> str:
        if value.lower() in {"change-me", "secret", "changeme"}:
            raise ValueError("JWT_SECRET es demasiado débil")
        return value

    @property
    def cors_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
