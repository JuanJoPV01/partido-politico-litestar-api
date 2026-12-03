"""Puertos de entrada para los casos de uso de usuarios y autenticación."""

from __future__ import annotations

from typing import Protocol

from src.application.dto.commands import (
    ActualizarUsuarioCommand,
    CrearUsuarioCommand,
    LoginCommand,
    RegistrarUsuarioCommand,
)
from src.application.dto.queries import ListarUsuariosQuery
from src.application.dto.responses import (
    MensajeResponse,
    PaginaUsuariosResponse,
    TokenResponse,
    UsuarioResponse,
)


class UsuarioUseCase(Protocol):
    async def crear(self, command: CrearUsuarioCommand) -> UsuarioResponse: ...

    async def listar(self, query: ListarUsuariosQuery) -> PaginaUsuariosResponse: ...

    async def obtener(self, usuario_id: int) -> UsuarioResponse: ...

    async def actualizar(
        self,
        usuario_id: int,
        command: ActualizarUsuarioCommand,
        actor_id: int,
    ) -> UsuarioResponse: ...

    async def eliminar(self, usuario_id: int, actor_id: int) -> MensajeResponse: ...


class AuthUseCase(Protocol):
    async def login(self, command: LoginCommand) -> TokenResponse: ...

    async def registrar(self, command: RegistrarUsuarioCommand) -> UsuarioResponse: ...

    async def perfil(self, usuario_id: int) -> UsuarioResponse: ...
