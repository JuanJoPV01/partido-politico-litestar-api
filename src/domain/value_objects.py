"""Objetos de valor (Value Objects) del dominio.

Cada VO valida sus propias invariantes y se construye una sola vez. Así las
reglas no dependen de Pydantic, de Litestar ni de la base de datos.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from src.domain.constants import (
    CARGOS_MAX,
    CARGOS_MIN,
    EMAIL_MAX,
    ESLOGAN_MAX,
    NOMBRE_PARTIDO_MAX,
    NOMBRE_PARTIDO_MIN,
    NOMBRE_PERSONA_MAX,
    NOMBRE_PERSONA_MIN,
    PAIS_MAX,
    PAIS_MIN,
    PASSWORD_MAX,
    PASSWORD_MIN,
)
from src.domain.exceptions import ReglaNegocioViolada

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")
_LETRA_RE = re.compile(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]")


def _limpiar_texto(valor: str, campo: str) -> str:
    if not isinstance(valor, str):
        raise ReglaNegocioViolada(f"{campo} debe ser texto")
    limpio = " ".join(valor.split())
    if any(ord(c) < 32 for c in limpio):
        raise ReglaNegocioViolada(f"{campo} contiene caracteres no permitidos")
    return limpio


@dataclass(frozen=True, slots=True)
class NombrePartido:
    valor: str

    def __post_init__(self) -> None:
        limpio = _limpiar_texto(self.valor, "El nombre del partido")
        if not (NOMBRE_PARTIDO_MIN <= len(limpio) <= NOMBRE_PARTIDO_MAX):
            raise ReglaNegocioViolada(
                f"El nombre del partido debe tener entre {NOMBRE_PARTIDO_MIN} y "
                f"{NOMBRE_PARTIDO_MAX} caracteres"
            )
        if not _LETRA_RE.search(limpio):
            raise ReglaNegocioViolada("El nombre del partido debe contener al menos una letra")
        object.__setattr__(self, "valor", limpio)


@dataclass(frozen=True, slots=True)
class Eslogan:
    valor: str = ""

    def __post_init__(self) -> None:
        limpio = _limpiar_texto(self.valor, "El eslogan")
        if len(limpio) > ESLOGAN_MAX:
            raise ReglaNegocioViolada(f"El eslogan no puede superar {ESLOGAN_MAX} caracteres")
        object.__setattr__(self, "valor", limpio)


@dataclass(frozen=True, slots=True)
class NombrePersona:
    valor: str

    def __post_init__(self) -> None:
        limpio = _limpiar_texto(self.valor, "El nombre de la persona")
        if not (NOMBRE_PERSONA_MIN <= len(limpio) <= NOMBRE_PERSONA_MAX):
            raise ReglaNegocioViolada(
                f"El nombre de la persona debe tener entre {NOMBRE_PERSONA_MIN} y "
                f"{NOMBRE_PERSONA_MAX} caracteres"
            )
        if not _LETRA_RE.search(limpio):
            raise ReglaNegocioViolada("El nombre de la persona debe contener al menos una letra")
        object.__setattr__(self, "valor", limpio)


@dataclass(frozen=True, slots=True)
class Pais:
    valor: str

    def __post_init__(self) -> None:
        limpio = _limpiar_texto(self.valor, "El país")
        if not (PAIS_MIN <= len(limpio) <= PAIS_MAX):
            raise ReglaNegocioViolada(
                f"El país debe tener entre {PAIS_MIN} y {PAIS_MAX} caracteres"
            )
        if not _LETRA_RE.search(limpio):
            raise ReglaNegocioViolada("El país debe contener al menos una letra")
        object.__setattr__(self, "valor", limpio)


@dataclass(frozen=True, slots=True)
class CantidadCargos:
    valor: int

    def __post_init__(self) -> None:
        if isinstance(self.valor, bool) or not isinstance(self.valor, int):
            raise ReglaNegocioViolada("La cantidad de cargos debe ser un número entero")
        if not (CARGOS_MIN <= self.valor <= CARGOS_MAX):
            raise ReglaNegocioViolada(
                f"La cantidad de cargos debe estar entre {CARGOS_MIN} y {CARGOS_MAX}"
            )


@dataclass(frozen=True, slots=True)
class Email:
    valor: str

    def __post_init__(self) -> None:
        limpio = _limpiar_texto(self.valor, "El correo").lower()
        if len(limpio) > EMAIL_MAX or not _EMAIL_RE.match(limpio):
            raise ReglaNegocioViolada("El correo electrónico no tiene un formato válido")
        object.__setattr__(self, "valor", limpio)


@dataclass(frozen=True, slots=True)
class PasswordPlano:
    """Valida la política de contraseña antes de hashearla."""

    valor: str

    def __post_init__(self) -> None:
        if not isinstance(self.valor, str):
            raise ReglaNegocioViolada("La contraseña debe ser texto")
        if not (PASSWORD_MIN <= len(self.valor) <= PASSWORD_MAX):
            raise ReglaNegocioViolada(
                f"La contraseña debe tener entre {PASSWORD_MIN} y {PASSWORD_MAX} caracteres"
            )
        if not any(c.isalpha() for c in self.valor):
            raise ReglaNegocioViolada("La contraseña debe incluir al menos una letra")
        if not any(c.isdigit() for c in self.valor):
            raise ReglaNegocioViolada("La contraseña debe incluir al menos un número")
