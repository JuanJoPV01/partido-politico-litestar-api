"""Modelos ORM. Son un detalle de infraestructura, no el dominio."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Index, Integer, String, UniqueConstraint, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(254), nullable=False, unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    rol: Mapped[str] = mapped_column(String(20), nullable=False, default="usuario", index=True)
    activo: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )


class PartidoModel(Base):
    __tablename__ = "partidos"
    __table_args__ = (
        UniqueConstraint("nombre", "pais", name="uq_partidos_nombre_pais"),
        Index("ix_partidos_pais", "pais"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    eslogan: Mapped[str] = mapped_column(String(200), nullable=False, default="")
    presidente: Mapped[str] = mapped_column(String(120), nullable=False)
    secretario: Mapped[str] = mapped_column(String(120), nullable=False)
    tesorero: Mapped[str] = mapped_column(String(120), nullable=False)
    pais: Mapped[str] = mapped_column(String(80), nullable=False)
    num_presidentes: Mapped[int] = mapped_column(Integer, nullable=False, default=1)
    num_gobernadores: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    num_alcaldes: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    num_concejales: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    num_congresistas: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
