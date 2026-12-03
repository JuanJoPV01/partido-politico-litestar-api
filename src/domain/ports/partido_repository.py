"""Puerto de salida para persistir partidos políticos."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from src.domain.models import PartidoPolitico


@runtime_checkable
class PartidoRepository(Protocol):
    async def crear(self, partido: PartidoPolitico) -> PartidoPolitico: ...

    async def obtener_por_id(self, partido_id: int) -> PartidoPolitico | None: ...

    async def listar(
        self,
        *,
        offset: int,
        limit: int,
        buscar: str | None = None,
        pais: str | None = None,
    ) -> tuple[list[PartidoPolitico], int]: ...

    async def actualizar(self, partido: PartidoPolitico) -> PartidoPolitico: ...

    async def eliminar(self, partido_id: int) -> bool: ...

    async def existe_nombre_en_pais(
        self,
        nombre: str,
        pais: str,
        excluir_id: int | None = None,
    ) -> bool: ...

    async def estadisticas(self) -> dict[str, int]: ...
