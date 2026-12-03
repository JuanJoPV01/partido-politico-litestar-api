"""Configuración del motor SQLAlchemy y de las sesiones."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from src.adapters.outbound.persistence.models import Base

logger = logging.getLogger(__name__)


def normalizar_database_url(url: str) -> str:
    """Acepta URLs de Neon/Render/Supabase y las adapta a SQLAlchemy async."""
    if url.startswith("postgres://"):
        url = "postgresql+psycopg://" + url[len("postgres://") :]
    elif url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    elif url.startswith("sqlite:///") and not url.startswith("sqlite+aiosqlite:///"):
        url = "sqlite+aiosqlite:///" + url[len("sqlite:///") :]
    return url


class Database:
    def __init__(self, url: str, echo: bool = False) -> None:
        self.url = normalizar_database_url(url)
        self._preparar_directorio_sqlite()
        self.engine: AsyncEngine = create_async_engine(
            self.url,
            echo=echo,
            pool_pre_ping=True,
        )
        self.session_factory = async_sessionmaker(
            bind=self.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )

    def _preparar_directorio_sqlite(self) -> None:
        if not self.url.startswith("sqlite"):
            return
        ruta = self.url.split("///", 1)[-1]
        if ruta in {"", ":memory:"} or ruta.startswith("file:"):
            return
        Path(ruta).expanduser().parent.mkdir(parents=True, exist_ok=True)

    async def init(self) -> None:
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Base de datos inicializada (%s)", self.url.split("://", 1)[0])

    async def dispose(self) -> None:
        await self.engine.dispose()

    @asynccontextmanager
    async def session(self) -> AsyncIterator[AsyncSession]:
        async with self.session_factory() as session:
            yield session
