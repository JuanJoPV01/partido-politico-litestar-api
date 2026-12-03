"""Excepciones del dominio.

La capa de entrada (REST) las traduce a códigos HTTP. El dominio no conoce
Litestar ni SQLAlchemy.
"""

from __future__ import annotations


class ErrorDominio(Exception):
    """Raíz de todos los errores controlados del dominio."""


class ReglaNegocioViolada(ErrorDominio):
    """Una regla del caso de uso no se cumple (HTTP 400)."""


class EntidadNoEncontrada(ErrorDominio):
    """El recurso solicitado no existe (HTTP 404)."""


class ConflictoUnicidad(ErrorDominio):
    """Ya existe un registro con esos datos únicos (HTTP 409)."""


class CredencialesInvalidas(ErrorDominio):
    """Correo o contraseña incorrectos (HTTP 401)."""


class TokenInvalido(ErrorDominio):
    """JWT ausente, mal formado o expirado (HTTP 401)."""


class PermisoDenegado(ErrorDominio):
    """El usuario autenticado no tiene el rol requerido (HTTP 403)."""
