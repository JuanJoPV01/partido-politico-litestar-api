"""Implementación del puerto TokenService con PyJWT (HS256)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import jwt

from src.domain.exceptions import TokenInvalido
from src.domain.models import Usuario


class JwtTokenService:
    def __init__(
        self,
        secret: str,
        algorithm: str,
        issuer: str,
        audience: str,
        expire_minutes: int,
    ) -> None:
        self._secret = secret
        self._algorithm = algorithm
        self._issuer = issuer
        self._audience = audience
        self._expire_minutes = expire_minutes

    def crear_access_token(self, usuario: Usuario) -> tuple[str, int]:
        if usuario.id is None:
            raise TokenInvalido("No se puede emitir un token para un usuario sin id")
        ahora = datetime.now(UTC)
        expira = ahora + timedelta(minutes=self._expire_minutes)
        payload = {
            "sub": str(usuario.id),
            "email": usuario.email,
            "rol": usuario.rol.value,
            "type": "access",
            "iss": self._issuer,
            "aud": self._audience,
            "iat": ahora,
            "exp": expira,
            "jti": uuid.uuid4().hex,
        }
        token = jwt.encode(payload, self._secret, algorithm=self._algorithm)
        return token, int((expira - ahora).total_seconds())

    def decodificar(self, token: str) -> dict[str, object]:
        try:
            payload = jwt.decode(
                token,
                self._secret,
                algorithms=[self._algorithm],
                audience=self._audience,
                issuer=self._issuer,
                leeway=10,
                options={"require": ["exp", "iat", "sub", "iss", "aud"]},
            )
        except jwt.PyJWTError as exc:
            raise TokenInvalido("Token inválido o expirado") from exc

        if payload.get("type") != "access":
            raise TokenInvalido("El token no es de acceso")
        return payload
