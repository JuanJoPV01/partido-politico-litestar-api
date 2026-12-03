"""Traducción de errores de dominio a respuestas HTTP."""

from __future__ import annotations

import logging

from litestar.connection import Request
from litestar.response import Response
from sqlalchemy.exc import SQLAlchemyError

from src.domain.exceptions import (
    ConflictoUnicidad,
    CredencialesInvalidas,
    EntidadNoEncontrada,
    PermisoDenegado,
    ReglaNegocioViolada,
    TokenInvalido,
)

logger = logging.getLogger(__name__)


def _respuesta_error(
    status_code: int,
    detail: str,
    error: str,
    headers: dict[str, str] | None = None,
) -> Response:
    return Response(
        content={
            "status_code": status_code,
            "detail": detail,
            "error": error,
        },
        status_code=status_code,
        media_type="application/json",
        headers=headers,
    )


def manejar_regla_negocio(
    request: Request, exc: ReglaNegocioViolada
) -> Response:
    return _respuesta_error(400, str(exc), "regla_negocio")


def manejar_entidad_no_encontrada(
    request: Request, exc: EntidadNoEncontrada
) -> Response:
    return _respuesta_error(404, str(exc), "no_encontrado")


def manejar_conflicto(request: Request, exc: ConflictoUnicidad) -> Response:
    return _respuesta_error(409, str(exc), "conflicto")


def manejar_credenciales(request: Request, exc: CredencialesInvalidas) -> Response:
    return _respuesta_error(
        401,
        str(exc),
        "credenciales_invalidas",
        headers={"WWW-Authenticate": "Bearer"},
    )


def manejar_token_invalido(request: Request, exc: TokenInvalido) -> Response:
    return _respuesta_error(
        401,
        str(exc),
        "token_invalido",
        headers={"WWW-Authenticate": "Bearer"},
    )


def manejar_permiso(request: Request, exc: PermisoDenegado) -> Response:
    return _respuesta_error(403, str(exc), "permiso_denegado")


def manejar_error_sql(request: Request, exc: SQLAlchemyError) -> Response:
    logger.exception("Error de base de datos", exc_info=exc)
    return _respuesta_error(
        500,
        "Ocurrió un error al acceder a la base de datos",
        "error_base_datos",
    )
