"""Puertos de entrada para los casos de uso de partidos."""

from __future__ import annotations

from typing import Protocol

from src.application.dto.commands import (
    ActualizarPartidoCommand,
    CrearPartidoCommand,
)
from src.application.dto.queries import ListarPartidosQuery
from src.application.dto.responses import (
    EstadisticasResponse,
    MensajeResponse,
    PaginaPartidosResponse,
    PartidoResponse,
)


class PartidoUseCase(Protocol):
    async def crear(self, command: CrearPartidoCommand) -> PartidoResponse: ...

    async def listar(self, query: ListarPartidosQuery) -> PaginaPartidosResponse: ...

    async def obtener(self, partido_id: int) -> PartidoResponse: ...

    async def actualizar(
        self,
        partido_id: int,
        command: ActualizarPartidoCommand,
    ) -> PartidoResponse: ...

    async def eliminar(self, partido_id: int) -> MensajeResponse: ...

    async def estadisticas(self) -> EstadisticasResponse: ...
