"""Controlador REST de usuarios. Todas las rutas requieren rol admin."""

from __future__ import annotations

from typing import Annotated

from litestar import Controller, delete, get, patch, post
from litestar.di import NamedDependency
from litestar.params import FromPath, JSONBody, QueryParameter

from src.application.dto.queries import ListarUsuariosQuery
from src.application.services.usuario_service import UsuarioService
from src.domain.models import Usuario
from src.entrypoints.rest.v1 import mappers
from src.entrypoints.rest.v1.schemas import (
    MensajeResponse,
    PaginaUsuariosResponse,
    UsuarioCreateRequest,
    UsuarioResponse,
    UsuarioUpdateRequest,
)

SEGURIDAD_BEARER = [{"BearerAuth": []}]


class UsuariosController(Controller):
    path = "/api/v1/users"
    tags = ["Usuarios"]
    security = SEGURIDAD_BEARER

    @get(
        "/",
        summary="Listar usuarios",
        description="Solo administrador. Permite buscar por nombre o correo.",
        status_code=200,
    )
    async def listar(
        self,
        current_admin: NamedDependency[Usuario],
        usuario_service: NamedDependency[UsuarioService],
        limit: Annotated[int, QueryParameter(ge=1, le=100)] = 20,
        offset: Annotated[int, QueryParameter(ge=0)] = 0,
        buscar: Annotated[str | None, QueryParameter(max_length=100)] = None,
    ) -> PaginaUsuariosResponse:
        resultado = await usuario_service.listar(
            ListarUsuariosQuery(offset=offset, limit=limit, buscar=buscar)
        )
        return mappers.pagina_usuarios_response(resultado)

    @post(
        "/",
        summary="Crear usuario",
        description="Solo administrador. La contraseña se guarda como hash Argon2.",
        status_code=201,
    )
    async def crear(
        self,
        data: JSONBody[UsuarioCreateRequest],
        current_admin: NamedDependency[Usuario],
        usuario_service: NamedDependency[UsuarioService],
    ) -> UsuarioResponse:
        resultado = await usuario_service.crear(mappers.usuario_create_a_command(data))
        return mappers.usuario_response(resultado)

    @get(
        "/{usuario_id:int}",
        summary="Consultar usuario por id",
        description="Solo administrador.",
        status_code=200,
    )
    async def obtener(
        self,
        usuario_id: FromPath[int],
        current_admin: NamedDependency[Usuario],
        usuario_service: NamedDependency[UsuarioService],
    ) -> UsuarioResponse:
        resultado = await usuario_service.obtener(usuario_id)
        return mappers.usuario_response(resultado)

    @patch(
        "/{usuario_id:int}",
        summary="Actualizar usuario",
        description=(
            "Solo administrador. No permite eliminar el último administrador "
            "activo ni quitarse permisos a sí mismo."
        ),
        status_code=200,
    )
    async def actualizar(
        self,
        usuario_id: FromPath[int],
        data: JSONBody[UsuarioUpdateRequest],
        current_admin: NamedDependency[Usuario],
        usuario_service: NamedDependency[UsuarioService],
    ) -> UsuarioResponse:
        resultado = await usuario_service.actualizar(
            usuario_id,
            mappers.usuario_update_a_command(data),
            actor_id=current_admin.id or 0,
        )
        return mappers.usuario_response(resultado)

    @delete(
        "/{usuario_id:int}",
        summary="Eliminar usuario",
        description="Solo administrador. No permite eliminarse a sí mismo.",
        status_code=200,
    )
    async def eliminar(
        self,
        usuario_id: FromPath[int],
        current_admin: NamedDependency[Usuario],
        usuario_service: NamedDependency[UsuarioService],
    ) -> MensajeResponse:
        resultado = await usuario_service.eliminar(
            usuario_id, actor_id=current_admin.id or 0
        )
        return mappers.mensaje_response(resultado)
