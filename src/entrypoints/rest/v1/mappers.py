"""Mappers entre DTOs de aplicación y DTOs REST."""

from __future__ import annotations

from src.application.dto.commands import (
    ActualizarPartidoCommand,
    ActualizarUsuarioCommand,
    CrearPartidoCommand,
    CrearUsuarioCommand,
    LoginCommand,
    RegistrarUsuarioCommand,
)
from src.application.dto.responses import (
    EstadisticasResponse as EstadisticasApp,
)
from src.application.dto.responses import (
    MensajeResponse as MensajeApp,
)
from src.application.dto.responses import (
    PaginaPartidosResponse as PaginaPartidosApp,
)
from src.application.dto.responses import (
    PaginaUsuariosResponse as PaginaUsuariosApp,
)
from src.application.dto.responses import (
    PartidoResponse as PartidoApp,
)
from src.application.dto.responses import (
    TokenResponse as TokenApp,
)
from src.application.dto.responses import (
    UsuarioResponse as UsuarioApp,
)
from src.entrypoints.rest.v1.schemas import (
    EstadisticasResponse,
    LoginRequest,
    MensajeResponse,
    PaginaPartidosResponse,
    PaginaUsuariosResponse,
    PartidoCreateRequest,
    PartidoResponse,
    PartidoUpdateRequest,
    RegistroRequest,
    TokenResponse,
    UsuarioCreateRequest,
    UsuarioResponse,
    UsuarioUpdateRequest,
)


def partido_create_a_command(data: PartidoCreateRequest) -> CrearPartidoCommand:
    return CrearPartidoCommand(
        nombre=data.nombre,
        eslogan=data.eslogan,
        presidente=data.presidente,
        secretario=data.secretario,
        tesorero=data.tesorero,
        pais=data.pais,
        num_presidentes=data.num_presidentes,
        num_gobernadores=data.num_gobernadores,
        num_alcaldes=data.num_alcaldes,
        num_concejales=data.num_concejales,
        num_congresistas=data.num_congresistas,
    )


def partido_update_a_command(data: PartidoUpdateRequest) -> ActualizarPartidoCommand:
    return ActualizarPartidoCommand(
        nombre=data.nombre,
        eslogan=data.eslogan,
        presidente=data.presidente,
        secretario=data.secretario,
        tesorero=data.tesorero,
        pais=data.pais,
        num_presidentes=data.num_presidentes,
        num_gobernadores=data.num_gobernadores,
        num_alcaldes=data.num_alcaldes,
        num_concejales=data.num_concejales,
        num_congresistas=data.num_congresistas,
    )


def usuario_create_a_command(data: UsuarioCreateRequest) -> CrearUsuarioCommand:
    return CrearUsuarioCommand(
        nombre=data.nombre,
        email=str(data.email),
        password=data.password,
        rol=data.rol,
    )


def usuario_update_a_command(data: UsuarioUpdateRequest) -> ActualizarUsuarioCommand:
    return ActualizarUsuarioCommand(
        nombre=data.nombre,
        email=str(data.email) if data.email is not None else None,
        password=data.password,
        rol=data.rol,
        activo=data.activo,
    )


def login_a_command(data: LoginRequest) -> LoginCommand:
    return LoginCommand(email=str(data.email), password=data.password)


def registro_a_command(data: RegistroRequest) -> RegistrarUsuarioCommand:
    return RegistrarUsuarioCommand(
        nombre=data.nombre,
        email=str(data.email),
        password=data.password,
    )


def partido_response(data: PartidoApp) -> PartidoResponse:
    return PartidoResponse.model_validate(data, from_attributes=True)


def usuario_response(data: UsuarioApp) -> UsuarioResponse:
    return UsuarioResponse.model_validate(data, from_attributes=True)


def pagina_partidos_response(data: PaginaPartidosApp) -> PaginaPartidosResponse:
    return PaginaPartidosResponse(
        items=[partido_response(item) for item in data.items],
        total=data.total,
        offset=data.offset,
        limit=data.limit,
    )


def pagina_usuarios_response(data: PaginaUsuariosApp) -> PaginaUsuariosResponse:
    return PaginaUsuariosResponse(
        items=[usuario_response(item) for item in data.items],
        total=data.total,
        offset=data.offset,
        limit=data.limit,
    )


def token_response(data: TokenApp) -> TokenResponse:
    return TokenResponse(
        access_token=data.access_token,
        token_type=data.token_type,
        expires_in=data.expires_in,
        usuario=usuario_response(data.usuario),
    )


def estadisticas_response(data: EstadisticasApp) -> EstadisticasResponse:
    return EstadisticasResponse.model_validate(data, from_attributes=True)


def mensaje_response(data: MensajeApp) -> MensajeResponse:
    return MensajeResponse(mensaje=data.mensaje)
