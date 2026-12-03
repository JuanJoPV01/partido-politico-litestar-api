"""Pruebas unitarias del dominio, sin HTTP ni base de datos."""

from __future__ import annotations

import pytest

from src.domain.constants import RolUsuario
from src.domain.exceptions import ReglaNegocioViolada
from src.domain.models import PartidoPolitico, Usuario
from src.domain.value_objects import (
    CantidadCargos,
    Email,
    Eslogan,
    NombrePartido,
    NombrePersona,
    Pais,
    PasswordPlano,
)

HASH_VALIDO = "$argon2id$v=19$m=65536,t=3,p=4$" + "x" * 40


def crear_partido(**overrides: object) -> PartidoPolitico:
    datos: dict[str, object] = {
        "nombre": "Alianza Ciudadana",
        "eslogan": "Por un país mejor",
        "presidente": "María Fernanda Rojas",
        "secretario": "Carlos Andrés Mejía",
        "tesorero": "Lucía Gómez",
        "pais": "Colombia",
        "num_presidentes": 3,
        "num_gobernadores": 8,
        "num_alcaldes": 120,
        "num_concejales": 450,
        "num_congresistas": 35,
    }
    datos.update(overrides)
    return PartidoPolitico.crear(**datos)  # type: ignore[arg-type]


class TestPartidoPolitico:
    def test_crea_partido_valido_y_calcula_total(self) -> None:
        partido = crear_partido()
        assert partido.nombre == "Alianza Ciudadana"
        assert partido.total_cargos == 3 + 8 + 120 + 450 + 35

    def test_normaliza_espacios_en_los_textos(self) -> None:
        partido = crear_partido(nombre="  Alianza   Ciudadana  ", pais=" Colombia ")
        assert partido.nombre == "Alianza Ciudadana"
        assert partido.pais == "Colombia"

    def test_rechaza_presidente_secretario_y_tesorero_repetidos(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="personas distintas"):
            crear_partido(secretario="María Fernanda Rojas")

    def test_la_comparacion_de_directivos_ignora_mayusculas(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="personas distintas"):
            crear_partido(tesorero="MARÍA FERNANDA ROJAS")

    def test_rechaza_cero_presidentes(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="al menos un presidente"):
            crear_partido(num_presidentes=0)

    def test_rechaza_cargos_negativos(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="entre 0 y 100000"):
            crear_partido(num_alcaldes=-1)

    def test_rechaza_nombre_sin_letras(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="al menos una letra"):
            crear_partido(nombre="12345")

    def test_actualizar_conserva_id_y_fechas(self) -> None:
        partido = crear_partido()
        actualizado = partido.actualizar(
            nombre="Alianza Renovada",
            eslogan="Nuevo eslogan",
            presidente="Pedro Pérez",
            secretario="Sofía Sánchez",
            tesorero="Marta Martínez",
            pais="Colombia",
            num_presidentes=1,
            num_gobernadores=0,
            num_alcaldes=0,
            num_concejales=0,
            num_congresistas=0,
        )
        assert actualizado.id == partido.id
        assert actualizado.nombre == "Alianza Renovada"
        assert actualizado.total_cargos == 1


class TestValueObjects:
    def test_email_se_normaliza_a_minusculas(self) -> None:
        assert Email("  Persona@Dominio.COM ").valor == "persona@dominio.com"

    def test_email_invalido(self) -> None:
        with pytest.raises(ReglaNegocioViolada):
            Email("sin-arroba")

    def test_password_debil_sin_numero(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="número"):
            PasswordPlano("sololetras")

    def test_password_corta(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="entre 8 y 128"):
            PasswordPlano("Ab1")

    def test_cantidad_de_cargos_rechaza_booleanos(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="número entero"):
            CantidadCargos(True)  # type: ignore[arg-type]

    def test_eslogan_vacio_es_valido(self) -> None:
        assert Eslogan("").valor == ""

    def test_nombre_partido_demasiado_corto(self) -> None:
        with pytest.raises(ReglaNegocioViolada):
            NombrePartido("AB")

    def test_pais_sin_letras(self) -> None:
        with pytest.raises(ReglaNegocioViolada):
            Pais("123")


class TestUsuario:
    def test_crea_usuario_con_hash(self) -> None:
        usuario = Usuario.crear(
            nombre="Usuario de Prueba",
            email="USUARIO@DOMINIO.COM",
            password_hash=HASH_VALIDO,
        )
        assert usuario.email == "usuario@dominio.com"
        assert usuario.rol is RolUsuario.USUARIO
        assert usuario.activo is True
        assert usuario.es_admin is False

    def test_rechaza_hash_demasiado_corto(self) -> None:
        with pytest.raises(ReglaNegocioViolada, match="hash"):
            Usuario.crear(
                nombre="Usuario de Prueba",
                email="usuario@dominio.com",
                password_hash="corto",
            )

    def test_actualizar_parcialmente(self) -> None:
        usuario = Usuario.crear(
            nombre="Usuario de Prueba",
            email="usuario@dominio.com",
            password_hash=HASH_VALIDO,
        )
        actualizado = usuario.actualizar(nombre="Otro Nombre", activo=False)
        assert actualizado.nombre == "Otro Nombre"
        assert actualizado.email == usuario.email
        assert actualizado.activo is False
