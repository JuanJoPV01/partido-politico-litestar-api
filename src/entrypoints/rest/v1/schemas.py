"""DTOs de entrada/salida de la API (Pydantic).

Los nombres Python van en snake_case, pero la API expone camelCase para
coincidir con los campos del ejercicio (numPresidentes, numAlcaldes, etc.).
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field
from pydantic.alias_generators import to_camel

from src.domain.constants import RolUsuario


class ApiModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
        str_strip_whitespace=True,
    )


class PartidoCreateRequest(ApiModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "nombre": "Alianza Ciudadana",
                "eslogan": "Por una Colombia más justa y transparente",
                "presidente": "María Fernanda Rojas",
                "secretario": "Carlos Andrés Mejía",
                "tesorero": "Lucía Gómez",
                "pais": "Colombia",
                "numPresidentes": 3,
                "numGobernadores": 8,
                "numAlcaldes": 120,
                "numConcejales": 450,
                "numCongresistas": 35,
            }
        },
    )

    nombre: str = Field(min_length=3, max_length=120, examples=["Alianza Ciudadana"])
    eslogan: str = Field(default="", max_length=200)
    presidente: str = Field(min_length=3, max_length=120, examples=["María Fernanda Rojas"])
    secretario: str = Field(min_length=3, max_length=120, examples=["Carlos Andrés Mejía"])
    tesorero: str = Field(min_length=3, max_length=120, examples=["Lucía Gómez"])
    pais: str = Field(min_length=2, max_length=80, examples=["Colombia"])
    num_presidentes: int = Field(default=1, ge=1, le=100_000)
    num_gobernadores: int = Field(default=0, ge=0, le=100_000)
    num_alcaldes: int = Field(default=0, ge=0, le=100_000)
    num_concejales: int = Field(default=0, ge=0, le=100_000)
    num_congresistas: int = Field(default=0, ge=0, le=100_000)


class PartidoUpdateRequest(PartidoCreateRequest):
    pass


class PartidoResponse(ApiModel):
    id: int
    nombre: str
    eslogan: str
    presidente: str
    secretario: str
    tesorero: str
    pais: str
    num_presidentes: int
    num_gobernadores: int
    num_alcaldes: int
    num_concejales: int
    num_congresistas: int
    total_cargos: int
    created_at: datetime | None = None
    updated_at: datetime | None = None


class PaginaPartidosResponse(ApiModel):
    items: list[PartidoResponse]
    total: int
    offset: int
    limit: int


class UsuarioCreateRequest(ApiModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "nombre": "Usuario de Prueba",
                "email": "usuario@partido.test",
                "password": "Usuario2026!Demo",
                "rol": "usuario",
            }
        },
    )

    nombre: str = Field(min_length=3, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    rol: RolUsuario = RolUsuario.USUARIO


class UsuarioUpdateRequest(ApiModel):
    nombre: str | None = Field(default=None, min_length=3, max_length=120)
    email: EmailStr | None = None
    password: str | None = Field(default=None, min_length=8, max_length=128)
    rol: RolUsuario | None = None
    activo: bool | None = None


class UsuarioResponse(ApiModel):
    id: int
    nombre: str
    email: EmailStr
    rol: RolUsuario
    activo: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None


class PaginaUsuariosResponse(ApiModel):
    items: list[UsuarioResponse]
    total: int
    offset: int
    limit: int


class LoginRequest(ApiModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "email": "admin@example.com",
                "password": "La contraseña se entrega en el PDF",
            }
        },
    )

    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class RegistroRequest(ApiModel):
    nombre: str = Field(min_length=3, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class TokenResponse(ApiModel):
    access_token: str
    token_type: str
    expires_in: int
    usuario: UsuarioResponse


class EstadisticasResponse(ApiModel):
    total_partidos: int
    total_gobernadores: int
    total_alcaldes: int
    total_concejales: int
    total_congresistas: int
    total_presidentes: int
    total_cargos: int


class MensajeResponse(ApiModel):
    mensaje: str


class ErrorResponse(ApiModel):
    status_code: int
    detail: str
    error: str | None = None


class HealthResponse(ApiModel):
    status: str
    version: str
    database: str


class EjemploRespuestaError(ApiModel):
    """Solo se usa para documentar ejemplos en Swagger."""

    detalle: dict[str, Any] = Field(default_factory=dict)
