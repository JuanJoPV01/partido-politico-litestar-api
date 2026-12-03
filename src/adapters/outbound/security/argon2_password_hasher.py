"""Implementación del puerto PasswordHasher con Argon2."""

from __future__ import annotations

from pwdlib import PasswordHash


class Argon2PasswordHasher:
    def __init__(self) -> None:
        self._password_hash = PasswordHash.recommended()

    def hashear(self, password: str) -> str:
        return self._password_hash.hash(password)

    def verificar(self, password: str, password_hash: str) -> bool:
        try:
            return self._password_hash.verify(password, password_hash)
        except Exception:
            # Un hash corrupto o de otro algoritmo no debe romper el login.
            return False
