from __future__ import annotations

from src.application.dto.responses import UsuarioResponse
from src.domain.models import Usuario


def usuario_a_response(usuario: Usuario) -> UsuarioResponse:
    if usuario.id is None:
        raise ValueError("No se puede mapear un usuario sin id")
    return UsuarioResponse(
        id=usuario.id,
        nombre=usuario.nombre,
        email=usuario.email,
        rol=usuario.rol,
        activo=usuario.activo,
        created_at=usuario.created_at,
        updated_at=usuario.updated_at,
    )
