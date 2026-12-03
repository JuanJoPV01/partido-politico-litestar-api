"""Inyección de dependencias y validación del JWT.

Aquí se une la infraestructura con la aplicación: se construyen los
repositorios SQLAlchemy, los servicios de casos de uso y el usuario actual.
"""

from __future__ import annotations

from typing import AsyncIterator

from litestar.connection import Request
from litestar.di import NamedDependency
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.outbound.persistence.database import Database
from src.adapters.outbound.persistence.partido_repository import (
    SqlAlchemyPartidoRepository,
)
from src.adapters.outbound.persistence.usuario_repository import (
    SqlAlchemyUsuarioRepository,
)
from src.adapters.outbound.security.argon2_password_hasher import (
    Argon2PasswordHasher,
)
from src.adapters.outbound.security.jwt_token_service import JwtTokenService
from src.application.services.auth_service import AuthService
from src.application.services.partido_service import PartidoService
from src.application.services.usuario_service import UsuarioService
from src.config import Settings
from src.domain.exceptions import PermisoDenegado, TokenInvalido
from src.domain.models import Usuario
from src.domain.ports.partido_repository import PartidoRepository
from src.domain.ports.token_service import TokenService
from src.domain.ports.usuario_repository import UsuarioRepository


async def provide_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    db: Database = request.app.state.db
    async with db.session() as session:
        yield session


def provide_settings(request: Request) -> Settings:
    return request.app.state.settings


def provide_password_hasher(request: Request) -> Argon2PasswordHasher:
    return request.app.state.password_hasher


def provide_token_service(settings: NamedDependency[Settings]) -> TokenService:
    return JwtTokenService(
        secret=settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
        issuer=settings.jwt_issuer,
        audience=settings.jwt_audience,
        expire_minutes=settings.access_token_expire_minutes,
    )


def provide_usuario_repository(
    db_session: NamedDependency[AsyncSession],
) -> UsuarioRepository:
    return SqlAlchemyUsuarioRepository(db_session)


def provide_partido_repository(
    db_session: NamedDependency[AsyncSession],
) -> PartidoRepository:
    return SqlAlchemyPartidoRepository(db_session)


def provide_usuario_service(
    usuario_repository: NamedDependency[UsuarioRepository],
    password_hasher: NamedDependency[Argon2PasswordHasher],
) -> UsuarioService:
    return UsuarioService(usuario_repository, password_hasher)


def provide_partido_service(
    partido_repository: NamedDependency[PartidoRepository],
) -> PartidoService:
    return PartidoService(partido_repository)


def provide_auth_service(
    usuario_repository: NamedDependency[UsuarioRepository],
    password_hasher: NamedDependency[Argon2PasswordHasher],
    token_service: NamedDependency[TokenService],
    usuario_service: NamedDependency[UsuarioService],
) -> AuthService:
    return AuthService(
        repositorio=usuario_repository,
        hasher=password_hasher,
        token_service=token_service,
        usuario_service=usuario_service,
    )


async def _resolver_usuario_autenticado(
    request: Request,
    usuario_repository: UsuarioRepository,
    token_service: TokenService,
) -> Usuario:
    authorization = request.headers.get("Authorization")
    if not authorization:
        raise TokenInvalido("Falta el encabezado Authorization: Bearer <token>")

    partes = authorization.split()
    if len(partes) != 2 or partes[0].lower() != "bearer":
        raise TokenInvalido("El encabezado debe tener el formato: Bearer <token>")

    payload = token_service.decodificar(partes[1])
    try:
        usuario_id = int(str(payload["sub"]))
    except (KeyError, TypeError, ValueError) as exc:
        raise TokenInvalido("El token no contiene un usuario válido") from exc

    usuario = await usuario_repository.obtener_por_id(usuario_id)
    if usuario is None or not usuario.activo:
        raise TokenInvalido("El usuario del token no existe o está inactivo")
    return usuario


async def provide_current_user(
    request: Request,
    usuario_repository: NamedDependency[UsuarioRepository],
    token_service: NamedDependency[TokenService],
) -> Usuario:
    return await _resolver_usuario_autenticado(
        request, usuario_repository, token_service
    )


async def provide_current_admin(
    request: Request,
    usuario_repository: NamedDependency[UsuarioRepository],
    token_service: NamedDependency[TokenService],
) -> Usuario:
    usuario = await _resolver_usuario_autenticado(
        request, usuario_repository, token_service
    )
    if not usuario.es_admin:
        raise PermisoDenegado("Esta operación requiere el rol de administrador")
    return usuario


def build_dependencies(settings: Settings) -> dict[str, object]:
    """Dependencias globales registradas en la app Litestar."""
    from litestar.di import Provide

    return {
        "settings": Provide(lambda: settings, use_cache=True, sync_to_thread=False),
        "db_session": Provide(provide_db_session),
        "password_hasher": Provide(provide_password_hasher, sync_to_thread=False),
        "token_service": Provide(provide_token_service, sync_to_thread=False),
        "usuario_repository": Provide(
            provide_usuario_repository, sync_to_thread=False
        ),
        "partido_repository": Provide(
            provide_partido_repository, sync_to_thread=False
        ),
        "usuario_service": Provide(provide_usuario_service, sync_to_thread=False),
        "partido_service": Provide(provide_partido_service, sync_to_thread=False),
        "auth_service": Provide(provide_auth_service, sync_to_thread=False),
        "current_user": Provide(provide_current_user),
        "current_admin": Provide(provide_current_admin),
    }
