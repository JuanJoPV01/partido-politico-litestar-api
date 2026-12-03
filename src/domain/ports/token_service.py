"""Puerto para emitir y validar tokens JWT."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from src.domain.models import Usuario


@runtime_checkable
class TokenService(Protocol):
    def crear_access_token(self, usuario: Usuario) -> tuple[str, int]:
        """Devuelve (token, segundos_de_vigencia)."""
        ...

    def decodificar(self, token: str) -> dict[str, object]:
        """Devuelve el payload o lanza TokenInvalido."""
        ...
