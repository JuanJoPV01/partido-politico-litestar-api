"""Casos de uso de autenticación y registro."""

from __future__ import annotations

from src.application.dto.commands import (
    CrearUsuarioCommand,
    LoginCommand,
    RegistrarUsuarioCommand,
)
from src.application.dto.responses import TokenResponse, UsuarioResponse
from src.application.mappers.usuario_mapper import usuario_a_response
from src.application.services.usuario_service import UsuarioService
from src.domain.constants import RolUsuario
from src.domain.exceptions import CredencialesInvalidas, TokenInvalido
from src.domain.ports.password_hasher import PasswordHasher
from src.domain.ports.token_service import TokenService
from src.domain.ports.usuario_repository import UsuarioRepository
from src.domain.value_objects import Email


class AuthService:
    def __init__(
        self,
        repositorio: UsuarioRepository,
        hasher: PasswordHasher,
        token_service: TokenService,
        usuario_service: UsuarioService,
    ) -> None:
        self._repositorio = repositorio
        self._hasher = hasher
        self._token_service = token_service
        self._usuario_service = usuario_service

    async def login(self, command: LoginCommand) -> TokenResponse:
        email = Email(command.email).valor
        usuario = await self._repositorio.obtener_por_email(email)
        if (
            usuario is None
            or not usuario.activo
            or not self._hasher.verificar(command.password, usuario.password_hash)
        ):
            raise CredencialesInvalidas("Correo o contraseña incorrectos")

        token, expires_in = self._token_service.crear_access_token(usuario)
        return TokenResponse(
            access_token=token,
            token_type="bearer",
            expires_in=expires_in,
            usuario=usuario_a_response(usuario),
        )

    async def registrar(self, command: RegistrarUsuarioCommand) -> UsuarioResponse:
        """Registro público: siempre crea un usuario con rol limitado."""
        return await self._usuario_service.crear(
            CrearUsuarioCommand(
                nombre=command.nombre,
                email=command.email,
                password=command.password,
                rol=RolUsuario.USUARIO,
            )
        )

    async def perfil(self, usuario_id: int) -> UsuarioResponse:
        usuario = await self._repositorio.obtener_por_id(usuario_id)
        if usuario is None or not usuario.activo:
            raise TokenInvalido("El usuario del token ya no está activo")
        return usuario_a_response(usuario)
