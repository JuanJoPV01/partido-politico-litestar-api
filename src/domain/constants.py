"""Constantes y reglas numéricas del dominio."""

from __future__ import annotations

from enum import StrEnum

# Longitudes permitidas
NOMBRE_PARTIDO_MIN = 3
NOMBRE_PARTIDO_MAX = 120
NOMBRE_PERSONA_MIN = 3
NOMBRE_PERSONA_MAX = 120
ESLOGAN_MAX = 200
PAIS_MIN = 2
PAIS_MAX = 80
EMAIL_MAX = 254
PASSWORD_MIN = 8
PASSWORD_MAX = 128

# Reglas de cargos
CARGOS_MIN = 0
CARGOS_MAX = 100_000
PRESIDENTES_MIN = 1


class RolUsuario(StrEnum):
    """Roles disponibles. Se guardan como texto en la base de datos."""

    ADMIN = "admin"
    USUARIO = "usuario"
