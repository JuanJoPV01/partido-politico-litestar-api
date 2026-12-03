"""Adaptador SQLAlchemy que implementa UsuarioRepository."""

from __future__ import annotations

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.outbound.persistence.mappers import (
    aplicar_usuario_a_modelo,
    usuario_a_dominio,
    usuario_a_modelo,
)
from src.adapters.outbound.persistence.models import UsuarioModel
from src.domain.constants import RolUsuario
from src.domain.exceptions import ConflictoUnicidad, EntidadNoEncontrada
from src.domain.models import Usuario


class SqlAlchemyUsuarioRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def crear(self, usuario: Usuario) -> Usuario:
        model = usuario_a_modelo(usuario)
        self._session.add(model)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictoUnicidad(
                f"Ya existe un usuario con el correo {usuario.email}"
            ) from exc
        await self._session.refresh(model)
        return usuario_a_dominio(model)

    async def obtener_por_id(self, usuario_id: int) -> Usuario | None:
        model = await self._session.get(UsuarioModel, usuario_id)
        return usuario_a_dominio(model) if model is not None else None

    async def obtener_por_email(self, email: str) -> Usuario | None:
        stmt = select(UsuarioModel).where(
            func.lower(UsuarioModel.email) == email.strip().lower()
        )
        model = await self._session.scalar(stmt)
        return usuario_a_dominio(model) if model is not None else None

    async def listar(
        self,
        *,
        offset: int,
        limit: int,
        buscar: str | None = None,
    ) -> tuple[list[Usuario], int]:
        filtros = []
        if buscar and buscar.strip():
            termino = f"%{buscar.strip().lower()}%"
            filtros.append(
                or_(
                    func.lower(UsuarioModel.nombre).like(termino),
                    func.lower(UsuarioModel.email).like(termino),
                )
            )

        total_stmt = select(func.count()).select_from(UsuarioModel).where(*filtros)
        total = int(await self._session.scalar(total_stmt) or 0)

        stmt = (
            select(UsuarioModel)
            .where(*filtros)
            .order_by(func.lower(UsuarioModel.nombre), UsuarioModel.id)
            .offset(offset)
            .limit(limit)
        )
        resultado = await self._session.scalars(stmt)
        return [usuario_a_dominio(model) for model in resultado.all()], total

    async def actualizar(self, usuario: Usuario) -> Usuario:
        if usuario.id is None:
            raise ValueError("El usuario a actualizar debe tener id")
        model = await self._session.get(UsuarioModel, usuario.id)
        if model is None:
            raise EntidadNoEncontrada(f"No existe el usuario con id {usuario.id}")
        aplicar_usuario_a_modelo(model, usuario)
        try:
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictoUnicidad(
                f"Ya existe un usuario con el correo {usuario.email}"
            ) from exc
        await self._session.refresh(model)
        return usuario_a_dominio(model)

    async def eliminar(self, usuario_id: int) -> bool:
        model = await self._session.get(UsuarioModel, usuario_id)
        if model is None:
            return False
        await self._session.delete(model)
        await self._session.commit()
        return True

    async def existe_email(self, email: str, excluir_id: int | None = None) -> bool:
        stmt = (
            select(func.count())
            .select_from(UsuarioModel)
            .where(func.lower(UsuarioModel.email) == email.strip().lower())
        )
        if excluir_id is not None:
            stmt = stmt.where(UsuarioModel.id != excluir_id)
        return bool(await self._session.scalar(stmt))

    async def contar_admins_activos(self) -> int:
        stmt = (
            select(func.count())
            .select_from(UsuarioModel)
            .where(
                UsuarioModel.rol == RolUsuario.ADMIN.value,
                UsuarioModel.activo.is_(True),
            )
        )
        return int(await self._session.scalar(stmt) or 0)
