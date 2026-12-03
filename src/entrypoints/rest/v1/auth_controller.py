"""Controlador REST de autenticación."""

from __future__ import annotations

from litestar import Controller, get, post
from litestar.di import NamedDependency
from litestar.params import JSONBody

from src.application.services.auth_service import AuthService
from src.domain.models import Usuario
from src.entrypoints.rest.v1 import mappers
from src.entrypoints.rest.v1.schemas import (
    LoginRequest,
    RegistroRequest,
    TokenResponse,
    UsuarioResponse,
)

SEGURIDAD_BEARER = [{"BearerAuth": []}]


class AuthController(Controller):
    path = "/api/v1/auth"
    tags = ["Autenticación"]

    @post(
        "/login",
        summary="Iniciar sesión",
        description=(
            "Valida el correo y la contraseña y devuelve un JWT. "
            "Copia `accessToken` y envíalo como `Authorization: Bearer <token>`."
        ),
        status_code=200,
    )
    async def login(
        self,
        data: JSONBody[LoginRequest],
        auth_service: NamedDependency[AuthService],
    ) -> TokenResponse:
        resultado = await auth_service.login(mappers.login_a_command(data))
        return mappers.token_response(resultado)

    @post(
        "/register",
        summary="Registro público de usuario",
        description=(
            "Crea un usuario con rol `usuario` (permisos limitados). "
            "El registro público nunca permite crear administradores."
        ),
        status_code=201,
    )
    async def register(
        self,
        data: JSONBody[RegistroRequest],
        auth_service: NamedDependency[AuthService],
    ) -> UsuarioResponse:
        resultado = await auth_service.registrar(mappers.registro_a_command(data))
        return mappers.usuario_response(resultado)

    @get(
        "/me",
        summary="Perfil del usuario autenticado",
        description="Devuelve los datos del usuario dueño del JWT.",
        security=SEGURIDAD_BEARER,
        status_code=200,
    )
    async def me(
        self,
        current_user: NamedDependency[Usuario],
    ) -> UsuarioResponse:
        return UsuarioResponse.model_validate(current_user, from_attributes=True)
