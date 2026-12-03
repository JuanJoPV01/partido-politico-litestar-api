"""Datos iniciales: administrador de prueba y partidos de demostración."""

from __future__ import annotations

import logging

from sqlalchemy import func, select

from src.adapters.outbound.persistence.database import Database
from src.adapters.outbound.persistence.mappers import (
    partido_a_modelo,
    usuario_a_modelo,
)
from src.adapters.outbound.persistence.models import PartidoModel, UsuarioModel
from src.adapters.outbound.security.argon2_password_hasher import Argon2PasswordHasher
from src.config import Settings
from src.domain.constants import RolUsuario
from src.domain.models import PartidoPolitico, Usuario

logger = logging.getLogger(__name__)

PARTIDOS_DEMO = [
    {
        "nombre": "Alianza Ciudadana",
        "eslogan": "Por una Colombia más justa y transparente",
        "presidente": "María Fernanda Rojas",
        "secretario": "Carlos Andrés Mejía",
        "tesorero": "Lucía Gómez",
        "pais": "Colombia",
        "num_presidentes": 3,
        "num_gobernadores": 8,
        "num_alcaldes": 120,
        "num_concejales": 450,
        "num_congresistas": 35,
    },
    {
        "nombre": "Movimiento Renacer",
        "eslogan": "El futuro se construye con oportunidades",
        "presidente": "Jorge Luis Salazar",
        "secretario": "Ana Paula Chávez",
        "tesorero": "Miguel Ángel Torres",
        "pais": "Perú",
        "num_presidentes": 2,
        "num_gobernadores": 6,
        "num_alcaldes": 95,
        "num_concejales": 310,
        "num_congresistas": 22,
    },
    {
        "nombre": "Frente Progresista",
        "eslogan": "Un país de derechos, no de privilegios",
        "presidente": "Laura Elena Mendoza",
        "secretario": "Ricardo Flores",
        "tesorero": "Patricia Núñez",
        "pais": "México",
        "num_presidentes": 4,
        "num_gobernadores": 12,
        "num_alcaldes": 210,
        "num_concejales": 780,
        "num_congresistas": 68,
    },
    {
        "nombre": "Unidad Nacional",
        "eslogan": "Juntos por un Ecuador con futuro",
        "presidente": "Diego Alejandro Paredes",
        "secretario": "Sofía Herrera",
        "tesorero": "Andrés Villacís",
        "pais": "Ecuador",
        "num_presidentes": 2,
        "num_gobernadores": 5,
        "num_alcaldes": 70,
        "num_concejales": 240,
        "num_congresistas": 18,
    },
    {
        "nombre": "Partido Verde Esperanza",
        "eslogan": "Crecer sin destruir el planeta",
        "presidente": "Camila Ignacia Fuentes",
        "secretario": "Tomás Alejandro Vega",
        "tesorero": "Valentina Ríos",
        "pais": "Chile",
        "num_presidentes": 1,
        "num_gobernadores": 4,
        "num_alcaldes": 60,
        "num_concejales": 190,
        "num_congresistas": 14,
    },
]


async def crear_datos_iniciales(db: Database, settings: Settings) -> None:
    hasher = Argon2PasswordHasher()

    async with db.session() as session:
        existe_admin = await session.scalar(
            select(UsuarioModel).where(
                func.lower(UsuarioModel.email) == settings.admin_email.strip().lower()
            )
        )
        if existe_admin is None:
            admin = Usuario.crear(
                nombre=settings.admin_nombre,
                email=settings.admin_email,
                password_hash=hasher.hashear(settings.admin_password),
                rol=RolUsuario.ADMIN,
                activo=True,
            )
            session.add(usuario_a_modelo(admin))
            await session.commit()
            logger.info("Usuario administrador inicial creado: %s", settings.admin_email)

        if settings.seed_demo:
            total_partidos = int(
                await session.scalar(select(func.count()).select_from(PartidoModel)) or 0
            )
            if total_partidos == 0:
                for datos in PARTIDOS_DEMO:
                    partido = PartidoPolitico.crear(**datos)
                    session.add(partido_a_modelo(partido))
                await session.commit()
                logger.info("Se cargaron %s partidos de demostración", len(PARTIDOS_DEMO))
