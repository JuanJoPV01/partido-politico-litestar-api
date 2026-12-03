"""Composition root: aquí se construye la aplicación Litestar."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from litestar import Litestar
from litestar.config.cors import CORSConfig
from litestar.datastructures import State
from litestar.openapi import OpenAPIConfig
from litestar.openapi.plugins import RedocRenderPlugin, SwaggerRenderPlugin
from litestar.openapi.spec import Components, SecurityScheme
from litestar.plugins.pydantic import PydanticPlugin
from litestar.static_files import create_static_files_router
from sqlalchemy.exc import SQLAlchemyError

from src.adapters.outbound.persistence.database import Database
from src.adapters.outbound.persistence.seed import crear_datos_iniciales
from src.adapters.outbound.security.argon2_password_hasher import (
    Argon2PasswordHasher,
)
from src.config import Settings, get_settings
from src.domain.exceptions import (
    ConflictoUnicidad,
    CredencialesInvalidas,
    EntidadNoEncontrada,
    PermisoDenegado,
    ReglaNegocioViolada,
    TokenInvalido,
)
from src.entrypoints.rest.v1.auth_controller import AuthController
from src.entrypoints.rest.v1.dependencies import build_dependencies
from src.entrypoints.rest.v1.exception_handlers import (
    manejar_conflicto,
    manejar_credenciales,
    manejar_entidad_no_encontrada,
    manejar_error_sql,
    manejar_permiso,
    manejar_regla_negocio,
    manejar_token_invalido,
)
from src.entrypoints.rest.v1.partidos_controller import PartidosController
from src.entrypoints.rest.v1.usuarios_controller import UsuariosController
from src.entrypoints.rest.web import STATIC_DIR, docs, health, index

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None) -> Litestar:
    settings = settings or get_settings()
    logging.basicConfig(
        level=logging.DEBUG if settings.debug else logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    db = Database(settings.database_url, echo=settings.database_echo)
    password_hasher = Argon2PasswordHasher()

    @asynccontextmanager
    async def lifespan(app: Litestar):
        await db.init()
        await crear_datos_iniciales(db, settings)
        logger.info("Aplicación lista en entorno %s", settings.environment)
        yield
        await db.dispose()

    openapi_config = OpenAPIConfig(
        title=settings.app_name,
        version=settings.app_version,
        summary="Backend del ejercicio PartidoPolitico",
        description=(
            "API REST con arquitectura hexagonal, JWT y persistencia SQL.\n\n"
            "**Cómo autenticarse:**\n"
            "1. Ejecuta `POST /api/v1/auth/login` con un correo y contraseña válidos.\n"
            "2. Copia el valor de `accessToken`.\n"
            "3. Pulsa **Authorize** y pega el token (sin la palabra Bearer).\n\n"
            "**Permisos:** el rol `admin` gestiona usuarios y partidos; el rol "
            "`usuario` solo consulta partidos y su propio perfil."
        ),
        path="/schema",
        components=Components(
            security_schemes={
                "BearerAuth": SecurityScheme(
                    type="http",
                    scheme="bearer",
                    bearer_format="JWT",
                    description="JWT devuelto por /api/v1/auth/login",
                )
            }
        ),
        render_plugins=[
            SwaggerRenderPlugin(path="/swagger"),
            RedocRenderPlugin(path="/redoc"),
        ],
    )

    return Litestar(
        route_handlers=[
            AuthController,
            UsuariosController,
            PartidosController,
            index,
            docs,
            health,
            create_static_files_router(path="/static", directories=[STATIC_DIR]),
        ],
        state=State(
            {
                "db": db,
                "settings": settings,
                "password_hasher": password_hasher,
            }
        ),
        dependencies=build_dependencies(settings),
        openapi_config=openapi_config,
        cors_config=CORSConfig(
            allow_origins=settings.cors_origins_list,
            allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            allow_headers=["*"],
            allow_credentials=False,
        ),
        exception_handlers={
            ReglaNegocioViolada: manejar_regla_negocio,
            EntidadNoEncontrada: manejar_entidad_no_encontrada,
            ConflictoUnicidad: manejar_conflicto,
            CredencialesInvalidas: manejar_credenciales,
            TokenInvalido: manejar_token_invalido,
            PermisoDenegado: manejar_permiso,
            SQLAlchemyError: manejar_error_sql,
        },
        plugins=[PydanticPlugin(prefer_alias=True)],
        lifespan=[lifespan],
        debug=settings.debug,
    )
