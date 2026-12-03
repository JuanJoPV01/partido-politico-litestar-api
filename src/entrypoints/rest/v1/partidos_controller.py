"""Controlador REST de la entidad PartidoPolitico."""

from __future__ import annotations

from typing import Annotated

from litestar import Controller, delete, get, post, put
from litestar.di import NamedDependency
from litestar.params import FromPath, JSONBody, QueryParameter

from src.application.dto.queries import ListarPartidosQuery
from src.application.services.partido_service import PartidoService
from src.domain.models import Usuario
from src.entrypoints.rest.v1 import mappers
from src.entrypoints.rest.v1.schemas import (
    EstadisticasResponse,
    MensajeResponse,
    PaginaPartidosResponse,
    PartidoCreateRequest,
    PartidoResponse,
    PartidoUpdateRequest,
)

SEGURIDAD_BEARER = [{"BearerAuth": []}]


class PartidosController(Controller):
    path = "/api/v1/partidos"
    tags = ["Partidos políticos"]
    security = SEGURIDAD_BEARER

    @get(
        "/estadisticas",
        summary="Estadísticas agregadas",
        description=(
            "Suma de partidos y de cargos. Disponible para cualquier usuario "
            "autenticado."
        ),
        status_code=200,
    )
    async def estadisticas(
        self,
        current_user: NamedDependency[Usuario],
        partido_service: NamedDependency[PartidoService],
    ) -> EstadisticasResponse:
        resultado = await partido_service.estadisticas()
        return mappers.estadisticas_response(resultado)

    @get(
        "/",
        summary="Listar partidos",
        description=(
            "Listado paginado. Disponible para administradores y usuarios "
            "autenticados. Filtros: `buscar` y `pais`."
        ),
        status_code=200,
    )
    async def listar(
        self,
        current_user: NamedDependency[Usuario],
        partido_service: NamedDependency[PartidoService],
        limit: Annotated[int, QueryParameter(ge=1, le=100)] = 20,
        offset: Annotated[int, QueryParameter(ge=0)] = 0,
        buscar: Annotated[str | None, QueryParameter(max_length=100)] = None,
        pais: Annotated[str | None, QueryParameter(max_length=80)] = None,
    ) -> PaginaPartidosResponse:
        resultado = await partido_service.listar(
            ListarPartidosQuery(
                offset=offset,
                limit=limit,
                buscar=buscar,
                pais=pais,
            )
        )
        return mappers.pagina_partidos_response(resultado)

    @post(
        "/",
        summary="Crear partido",
        description=(
            "Solo administrador. Reglas: nombre único por país, al menos un "
            "presidente y presidente/secretario/tesorero distintos."
        ),
        status_code=201,
    )
    async def crear(
        self,
        data: JSONBody[PartidoCreateRequest],
        current_admin: NamedDependency[Usuario],
        partido_service: NamedDependency[PartidoService],
    ) -> PartidoResponse:
        resultado = await partido_service.crear(
            mappers.partido_create_a_command(data)
        )
        return mappers.partido_response(resultado)

    @get(
        "/{partido_id:int}",
        summary="Consultar partido por id",
        description="Disponible para cualquier usuario autenticado.",
        status_code=200,
    )
    async def obtener(
        self,
        partido_id: FromPath[int],
        current_user: NamedDependency[Usuario],
        partido_service: NamedDependency[PartidoService],
    ) -> PartidoResponse:
        resultado = await partido_service.obtener(partido_id)
        return mappers.partido_response(resultado)

    @put(
        "/{partido_id:int}",
        summary="Actualizar partido",
        description="Solo administrador. Reemplaza todos los campos editables.",
        status_code=200,
    )
    async def actualizar(
        self,
        partido_id: FromPath[int],
        data: JSONBody[PartidoUpdateRequest],
        current_admin: NamedDependency[Usuario],
        partido_service: NamedDependency[PartidoService],
    ) -> PartidoResponse:
        resultado = await partido_service.actualizar(
            partido_id, mappers.partido_update_a_command(data)
        )
        return mappers.partido_response(resultado)

    @delete(
        "/{partido_id:int}",
        summary="Eliminar partido",
        description="Solo administrador.",
        status_code=200,
    )
    async def eliminar(
        self,
        partido_id: FromPath[int],
        current_admin: NamedDependency[Usuario],
        partido_service: NamedDependency[PartidoService],
    ) -> MensajeResponse:
        resultado = await partido_service.eliminar(partido_id)
        return mappers.mensaje_response(resultado)
