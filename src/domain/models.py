"""Modelos del dominio (entidades y reglas del caso)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime
from typing import Self

from src.domain.constants import PRESIDENTES_MIN, RolUsuario
from src.domain.exceptions import ReglaNegocioViolada
from src.domain.value_objects import (
    CantidadCargos,
    Email,
    Eslogan,
    NombrePartido,
    NombrePersona,
    Pais,
)


@dataclass(frozen=True, slots=True)
class PartidoPolitico:
    """Entidad principal del ejercicio.

    Reglas de negocio:
    - El nombre es único por país (se valida también con una restricción SQL).
    - Presidente, secretario y tesorero son personas distintas.
    - Debe existir al menos un presidente registrado.
    - Todos los contadores de cargos son enteros no negativos.
    """

    id: int | None
    nombre: str
    eslogan: str
    presidente: str
    secretario: str
    tesorero: str
    pais: str
    num_presidentes: int
    num_gobernadores: int
    num_alcaldes: int
    num_concejales: int
    num_congresistas: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def crear(
        cls,
        *,
        nombre: str,
        eslogan: str,
        presidente: str,
        secretario: str,
        tesorero: str,
        pais: str,
        num_presidentes: int,
        num_gobernadores: int,
        num_alcaldes: int,
        num_concejales: int,
        num_congresistas: int,
        id: int | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> Self:
        nombre_vo = NombrePartido(nombre)
        eslogan_vo = Eslogan(eslogan)
        presidente_vo = NombrePersona(presidente)
        secretario_vo = NombrePersona(secretario)
        tesorero_vo = NombrePersona(tesorero)
        pais_vo = Pais(pais)

        cargos = {
            "num_presidentes": CantidadCargos(num_presidentes).valor,
            "num_gobernadores": CantidadCargos(num_gobernadores).valor,
            "num_alcaldes": CantidadCargos(num_alcaldes).valor,
            "num_concejales": CantidadCargos(num_concejales).valor,
            "num_congresistas": CantidadCargos(num_congresistas).valor,
        }

        if cargos["num_presidentes"] < PRESIDENTES_MIN:
            raise ReglaNegocioViolada(
                "El partido debe registrar al menos un presidente"
            )

        directivos = {
            "presidente": presidente_vo.valor,
            "secretario": secretario_vo.valor,
            "tesorero": tesorero_vo.valor,
        }
        normalizados = [valor.casefold() for valor in directivos.values()]
        if len(set(normalizados)) != len(normalizados):
            raise ReglaNegocioViolada(
                "El presidente, el secretario y el tesorero deben ser personas distintas"
            )

        return cls(
            id=id,
            nombre=nombre_vo.valor,
            eslogan=eslogan_vo.valor,
            presidente=presidente_vo.valor,
            secretario=secretario_vo.valor,
            tesorero=tesorero_vo.valor,
            pais=pais_vo.valor,
            created_at=created_at,
            updated_at=updated_at,
            **cargos,
        )

    def actualizar(
        self,
        *,
        nombre: str,
        eslogan: str,
        presidente: str,
        secretario: str,
        tesorero: str,
        pais: str,
        num_presidentes: int,
        num_gobernadores: int,
        num_alcaldes: int,
        num_concejales: int,
        num_congresistas: int,
    ) -> Self:
        nuevo = PartidoPolitico.crear(
            nombre=nombre,
            eslogan=eslogan,
            presidente=presidente,
            secretario=secretario,
            tesorero=tesorero,
            pais=pais,
            num_presidentes=num_presidentes,
            num_gobernadores=num_gobernadores,
            num_alcaldes=num_alcaldes,
            num_concejales=num_concejales,
            num_congresistas=num_congresistas,
        )
        return replace(
            nuevo,
            id=self.id,
            created_at=self.created_at,
            updated_at=self.updated_at,
        )

    @property
    def total_cargos(self) -> int:
        return (
            self.num_presidentes
            + self.num_gobernadores
            + self.num_alcaldes
            + self.num_concejales
            + self.num_congresistas
        )


@dataclass(frozen=True, slots=True)
class Usuario:
    """Usuario de la API. Nunca guarda la contraseña en texto plano."""

    id: int | None
    nombre: str
    email: str
    password_hash: str
    rol: RolUsuario
    activo: bool
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @classmethod
    def crear(
        cls,
        *,
        nombre: str,
        email: str,
        password_hash: str,
        rol: RolUsuario = RolUsuario.USUARIO,
        activo: bool = True,
        id: int | None = None,
        created_at: datetime | None = None,
        updated_at: datetime | None = None,
    ) -> Self:
        nombre_vo = NombrePersona(nombre)
        email_vo = Email(email)
        if not password_hash or len(password_hash) < 20:
            raise ReglaNegocioViolada("El hash de la contraseña no es válido")
        if not isinstance(rol, RolUsuario):
            raise ReglaNegocioViolada("El rol indicado no es válido")
        return cls(
            id=id,
            nombre=nombre_vo.valor,
            email=email_vo.valor,
            password_hash=password_hash,
            rol=rol,
            activo=activo,
            created_at=created_at,
            updated_at=updated_at,
        )

    @property
    def es_admin(self) -> bool:
        return self.rol is RolUsuario.ADMIN

    def actualizar(
        self,
        *,
        nombre: str | None = None,
        email: str | None = None,
        password_hash: str | None = None,
        rol: RolUsuario | None = None,
        activo: bool | None = None,
    ) -> Self:
        return replace(
            self,
            nombre=NombrePersona(nombre).valor if nombre is not None else self.nombre,
            email=Email(email).valor if email is not None else self.email,
            password_hash=password_hash if password_hash is not None else self.password_hash,
            rol=rol if rol is not None else self.rol,
            activo=activo if activo is not None else self.activo,
        )
