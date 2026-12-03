"""Puerto de salida para persistir usuarios."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from src.domain.models import Usuario


@runtime_checkable
class UsuarioRepository(Protocol):
    async def crear(self, usuario: Usuario) -> Usuario: ...

    async def obtener_por_id(self, usuario_id: int) -> Usuario | None: ...

    async def obtener_por_email(self, email: str) -> Usuario | None: ...

    async def listar(
        self,
        *,
        offset: int,
        limit: int,
        buscar: str | None = None,
    ) -> tuple[list[Usuario], int]: ...

    async def actualizar(self, usuario: Usuario) -> Usuario: ...

    async def eliminar(self, usuario_id: int) -> bool: ...

    async def existe_email(self, email: str, excluir_id: int | None = None) -> bool: ...

    async def contar_admins_activos(self) -> int: ...
