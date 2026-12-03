"""Comandos: intención de cambiar el estado del sistema."""

from __future__ import annotations

from dataclasses import dataclass

from src.domain.constants import RolUsuario


@dataclass(frozen=True, slots=True)
class CrearPartidoCommand:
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


@dataclass(frozen=True, slots=True)
class ActualizarPartidoCommand:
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


@dataclass(frozen=True, slots=True)
class CrearUsuarioCommand:
    nombre: str
    email: str
    password: str
    rol: RolUsuario = RolUsuario.USUARIO


@dataclass(frozen=True, slots=True)
class ActualizarUsuarioCommand:
    nombre: str | None = None
    email: str | None = None
    password: str | None = None
    rol: RolUsuario | None = None
    activo: bool | None = None


@dataclass(frozen=True, slots=True)
class RegistrarUsuarioCommand:
    nombre: str
    email: str
    password: str


@dataclass(frozen=True, slots=True)
class LoginCommand:
    email: str
    password: str
