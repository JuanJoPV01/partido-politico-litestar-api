"""Casos de uso de partidos políticos."""

from __future__ import annotations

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
from src.application.mappers.partido_mapper import partido_a_response
from src.domain.exceptions import ConflictoUnicidad, EntidadNoEncontrada
from src.domain.models import PartidoPolitico
from src.domain.ports.partido_repository import PartidoRepository


class PartidoService:
    """Implementa los puertos de entrada de partidos.

    Depende únicamente del puerto `PartidoRepository`; no sabe si los datos
    viven en SQLite, PostgreSQL o un servicio externo.
    """

    def __init__(self, repositorio: PartidoRepository) -> None:
        self._repositorio = repositorio

    async def crear(self, command: CrearPartidoCommand) -> PartidoResponse:
        partido = PartidoPolitico.crear(
            nombre=command.nombre,
            eslogan=command.eslogan,
            presidente=command.presidente,
            secretario=command.secretario,
            tesorero=command.tesorero,
            pais=command.pais,
            num_presidentes=command.num_presidentes,
            num_gobernadores=command.num_gobernadores,
            num_alcaldes=command.num_alcaldes,
            num_concejales=command.num_concejales,
            num_congresistas=command.num_congresistas,
        )
        if await self._repositorio.existe_nombre_en_pais(partido.nombre, partido.pais):
            raise ConflictoUnicidad(
                f"Ya existe el partido '{partido.nombre}' en {partido.pais}"
            )
        creado = await self._repositorio.crear(partido)
        return partido_a_response(creado)

    async def listar(self, query: ListarPartidosQuery) -> PaginaPartidosResponse:
        partidos, total = await self._repositorio.listar(
            offset=query.offset,
            limit=query.limit,
            buscar=query.buscar,
            pais=query.pais,
        )
        return PaginaPartidosResponse(
            items=[partido_a_response(partido) for partido in partidos],
            total=total,
            offset=query.offset,
            limit=query.limit,
        )

    async def obtener(self, partido_id: int) -> PartidoResponse:
        partido = await self._repositorio.obtener_por_id(partido_id)
        if partido is None:
            raise EntidadNoEncontrada(f"No existe el partido con id {partido_id}")
        return partido_a_response(partido)

    async def actualizar(
        self,
        partido_id: int,
        command: ActualizarPartidoCommand,
    ) -> PartidoResponse:
        actual = await self._repositorio.obtener_por_id(partido_id)
        if actual is None:
            raise EntidadNoEncontrada(f"No existe el partido con id {partido_id}")

        if (
            actual.nombre.casefold() != command.nombre.strip().casefold()
            or actual.pais.casefold() != command.pais.strip().casefold()
        ) and await self._repositorio.existe_nombre_en_pais(
            command.nombre, command.pais, excluir_id=partido_id
        ):
            raise ConflictoUnicidad(
                f"Ya existe el partido '{command.nombre.strip()}' en {command.pais.strip()}"
            )

        actualizado = actual.actualizar(
            nombre=command.nombre,
            eslogan=command.eslogan,
            presidente=command.presidente,
            secretario=command.secretario,
            tesorero=command.tesorero,
            pais=command.pais,
            num_presidentes=command.num_presidentes,
            num_gobernadores=command.num_gobernadores,
            num_alcaldes=command.num_alcaldes,
            num_concejales=command.num_concejales,
            num_congresistas=command.num_congresistas,
        )
        guardado = await self._repositorio.actualizar(actualizado)
        return partido_a_response(guardado)

    async def eliminar(self, partido_id: int) -> MensajeResponse:
        if not await self._repositorio.eliminar(partido_id):
            raise EntidadNoEncontrada(f"No existe el partido con id {partido_id}")
        return MensajeResponse(mensaje="Partido eliminado correctamente")

    async def estadisticas(self) -> EstadisticasResponse:
        datos = await self._repositorio.estadisticas()
        total_cargos = (
            datos.get("total_presidentes", 0)
            + datos.get("total_gobernadores", 0)
            + datos.get("total_alcaldes", 0)
            + datos.get("total_concejales", 0)
            + datos.get("total_congresistas", 0)
        )
        return EstadisticasResponse(
            total_partidos=datos.get("total_partidos", 0),
            total_presidentes=datos.get("total_presidentes", 0),
            total_gobernadores=datos.get("total_gobernadores", 0),
            total_alcaldes=datos.get("total_alcaldes", 0),
            total_concejales=datos.get("total_concejales", 0),
            total_congresistas=datos.get("total_congresistas", 0),
            total_cargos=total_cargos,
        )
