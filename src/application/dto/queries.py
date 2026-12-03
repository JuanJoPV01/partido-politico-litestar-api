"""Consultas: intención de leer el estado del sistema."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ListarPartidosQuery:
    offset: int = 0
    limit: int = 20
    buscar: str | None = None
    pais: str | None = None


@dataclass(frozen=True, slots=True)
class ObtenerPartidoQuery:
    partido_id: int


@dataclass(frozen=True, slots=True)
class ListarUsuariosQuery:
    offset: int = 0
    limit: int = 20
    buscar: str | None = None


@dataclass(frozen=True, slots=True)
class ObtenerUsuarioQuery:
    usuario_id: int
