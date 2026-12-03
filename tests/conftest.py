"""Fixtures compartidas por las pruebas.

Cada prueba usa una base SQLite temporal y una aplicación nueva, de modo que
los datos de una prueba nunca afectan a otra.
"""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
from litestar.testing import TestClient

from src.app_factory import create_app
from src.config import Settings

ADMIN_EMAIL = "admin@example.com"
ADMIN_PASSWORD = "Admin2026!Test"


@pytest.fixture()
def settings(tmp_path: Path) -> Settings:
    database_path = (tmp_path / "test.db").as_posix()
    return Settings(
        environment="test",
        debug=False,
        database_url=f"sqlite+aiosqlite:///{database_path}",
        jwt_secret="clave-de-pruebas-con-mas-de-32-caracteres-para-hs256",
        access_token_expire_minutes=30,
        admin_email=ADMIN_EMAIL,
        admin_password=ADMIN_PASSWORD,
        admin_nombre="Administrador de Pruebas",
        seed_demo=False,
        cors_origins="*",
    )


@pytest.fixture()
def client(settings: Settings) -> Iterator[TestClient]:
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client


def _login(client: TestClient, email: str, password: str) -> str:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200, response.text
    return response.json()["accessToken"]


@pytest.fixture()
def admin_headers(client: TestClient) -> dict[str, str]:
    token = _login(client, ADMIN_EMAIL, ADMIN_PASSWORD)
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture()
def usuario_headers(client: TestClient, admin_headers: dict[str, str]) -> dict[str, str]:
    response = client.post(
        "/api/v1/users/",
        headers=admin_headers,
        json={
            "nombre": "Usuario Consulta",
            "email": "consulta@partidopolitico.dev",
            "password": "Consulta2026!",
            "rol": "usuario",
        },
    )
    assert response.status_code == 201, response.text
    token = _login(client, "consulta@partidopolitico.dev", "Consulta2026!")
    return {"Authorization": f"Bearer {token}"}


def payload_partido(**overrides: object) -> dict[str, object]:
    data: dict[str, object] = {
        "nombre": "Alianza de Prueba",
        "eslogan": "Un eslogan de prueba",
        "presidente": "Ana María Pérez",
        "secretario": "Luis Fernando Gómez",
        "tesorero": "Carla Sofía Ruiz",
        "pais": "Colombia",
        "numPresidentes": 2,
        "numGobernadores": 3,
        "numAlcaldes": 10,
        "numConcejales": 20,
        "numCongresistas": 5,
    }
    data.update(overrides)
    return data
