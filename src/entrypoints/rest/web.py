"""Página web del cliente y endpoints de sistema."""

from __future__ import annotations

from pathlib import Path

from litestar import get
from litestar.di import NamedDependency
from litestar.response import File, Response
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.config import Settings
from src.entrypoints.rest.v1.schemas import HealthResponse

STATIC_DIR = Path(__file__).resolve().parents[2] / "static"


@get("/", include_in_schema=False)
async def index() -> File:
    return File(
        path=STATIC_DIR / "index.html",
        media_type="text/html",
        content_disposition_type="inline",
    )


@get("/docs", include_in_schema=False)
async def docs() -> Response:
    return Response(
        content=None,
        status_code=302,
        headers={"Location": "/schema/swagger"},
    )


@get(
    "/health",
    tags=["Sistema"],
    summary="Estado del servicio",
    description="Comprueba que la API y la base de datos responden.",
    status_code=200,
)
async def health(
    db_session: NamedDependency[AsyncSession],
    settings: NamedDependency[Settings],
) -> HealthResponse:
    await db_session.execute(text("SELECT 1"))
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        database="ok",
    )
