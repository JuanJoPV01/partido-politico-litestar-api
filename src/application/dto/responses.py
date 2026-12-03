"""DTOs de respuesta de la capa de aplicación."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from src.domain.constants import RolUsuario


@dataclass(frozen=True, slots=True)
class PartidoResponse:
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
    created_at: datetime | None
    updated_at: datetime | None


@dataclass(frozen=True, slots=True)
class UsuarioResponse:
    id: int
    nombre: str
    email: str
    rol: RolUsuario
    activo: bool
    created_at: datetime | None
    updated_at: datetime | None


@dataclass(frozen=True, slots=True)
class TokenResponse:
    access_token: str
    token_type: str
    expires_in: int
    usuario: UsuarioResponse


@dataclass(frozen=True, slots=True)
class PaginaPartidosResponse:
    items: list[PartidoResponse]
    total: int
    offset: int
    limit: int


@dataclass(frozen=True, slots=True)
class PaginaUsuariosResponse:
    items: list[UsuarioResponse]
    total: int
    offset: int
    limit: int


@dataclass(frozen=True, slots=True)
class EstadisticasResponse:
    total_partidos: int
    total_presidentes: int
    total_gobernadores: int
    total_alcaldes: int
    total_concejales: int
    total_congresistas: int
    total_cargos: int


@dataclass(frozen=True, slots=True)
class MensajeResponse:
    mensaje: str
