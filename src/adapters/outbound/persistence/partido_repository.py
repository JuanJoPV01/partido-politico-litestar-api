"""Adaptador SQLAlchemy que implementa PartidoRepository."""

from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.outbound.persistence.mappers import (
    aplicar_partido_a_modelo,
    partido_a_dominio,
    partido_a_modelo,
)
from src.adapters.outbound.persistence.models import PartidoModel
from src.domain.exceptions import ConflictoUnicidad, EntidadNoEncontrada
from src.domain.models import PartidoPolitico


class SqlAlchemyPartidoRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def crear(self, partido: PartidoPolitico) -> PartidoPolitico:
        model = partido_a_modelo(partido)
        self._session.add(model)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictoUnicidad(
                f"Ya existe el partido '{partido.nombre}' en {partido.pais}"
            ) from exc
        await self._session.refresh(model)
        return partido_a_dominio(model)

    async def obtener_por_id(self, partido_id: int) -> PartidoPolitico | None:
        model = await self._session.get(PartidoModel, partido_id)
        return partido_a_dominio(model) if model is not None else None

    async def listar(
        self,
        *,
        offset: int,
        limit: int,
        buscar: str | None = None,
        pais: str | None = None,
    ) -> tuple[list[PartidoPolitico], int]:
        filtros = []
        if buscar and buscar.strip():
            termino = f"%{buscar.strip().lower()}%"
            filtros.append(
                or_(
                    func.lower(PartidoModel.nombre).like(termino),
                    func.lower(PartidoModel.eslogan).like(termino),
                    func.lower(PartidoModel.presidente).like(termino),
                    func.lower(PartidoModel.pais).like(termino),
                )
            )
        if pais and pais.strip():
            filtros.append(func.lower(PartidoModel.pais) == pais.strip().lower())

        total_stmt = select(func.count()).select_from(PartidoModel).where(*filtros)
        total = int(await self._session.scalar(total_stmt) or 0)

        stmt = (
            select(PartidoModel)
            .where(*filtros)
            .order_by(func.lower(PartidoModel.nombre), PartidoModel.id)
            .offset(offset)
            .limit(limit)
        )
        resultado = await self._session.scalars(stmt)
        return [partido_a_dominio(model) for model in resultado.all()], total

    async def actualizar(self, partido: PartidoPolitico) -> PartidoPolitico:
        if partido.id is None:
            raise ValueError("El partido a actualizar debe tener id")
        model = await self._session.get(PartidoModel, partido.id)
        if model is None:
            raise EntidadNoEncontrada(f"No existe el partido con id {partido.id}")
        aplicar_partido_a_modelo(model, partido)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictoUnicidad(
                f"Ya existe el partido '{partido.nombre}' en {partido.pais}"
            ) from exc
        await self._session.refresh(model)
        return partido_a_dominio(model)

    async def eliminar(self, partido_id: int) -> bool:
        model = await self._session.get(PartidoModel, partido_id)
        if model is None:
            return False
        await self._session.delete(model)
        await self._session.commit()
        return True

    async def existe_nombre_en_pais(
        self,
        nombre: str,
        pais: str,
        excluir_id: int | None = None,
    ) -> bool:
        stmt = select(func.count()).select_from(PartidoModel).where(
            func.lower(PartidoModel.nombre) == nombre.strip().lower(),
            func.lower(PartidoModel.pais) == pais.strip().lower(),
        )
        if excluir_id is not None:
            stmt = stmt.where(PartidoModel.id != excluir_id)
        return bool(await self._session.scalar(stmt))

    async def estadisticas(self) -> dict[str, int]:
        stmt = select(
            func.count(PartidoModel.id),
            func.coalesce(func.sum(PartidoModel.num_presidentes), 0),
            func.coalesce(func.sum(PartidoModel.num_gobernadores), 0),
            func.coalesce(func.sum(PartidoModel.num_alcaldes), 0),
            func.coalesce(func.sum(PartidoModel.num_concejales), 0),
            func.coalesce(func.sum(PartidoModel.num_congresistas), 0),
        )
        fila = (await self._session.execute(stmt)).one()
        return {
            "total_partidos": int(fila[0] or 0),
            "total_presidentes": int(fila[1] or 0),
            "total_gobernadores": int(fila[2] or 0),
            "total_alcaldes": int(fila[3] or 0),
            "total_concejales": int(fila[4] or 0),
            "total_congresistas": int(fila[5] or 0),
        }
