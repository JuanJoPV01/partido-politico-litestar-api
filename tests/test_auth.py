"""Pruebas de autenticación, JWT y registro público."""

from __future__ import annotations

from litestar.testing import TestClient

from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD


class TestLogin:
    def test_login_correcto_devuelve_jwt_y_usuario_sin_password(
        self, client: TestClient
    ) -> None:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["tokenType"] == "bearer"
        assert data["accessToken"].count(".") == 2
        assert data["expiresIn"] > 0
        assert data["usuario"]["email"] == ADMIN_EMAIL
        assert data["usuario"]["rol"] == "admin"
        assert "password" not in data["usuario"]
        assert "passwordHash" not in data["usuario"]

    def test_login_con_password_incorrecta(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": ADMIN_EMAIL, "password": "PasswordIncorrecta1"},
        )
        assert response.status_code == 401
        assert response.json()["error"] == "credenciales_invalidas"

    def test_login_con_correo_inexistente(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "nadie@partidopolitico.dev", "password": "Algo2026!"},
        )
        assert response.status_code == 401

    def test_login_con_correo_mal_formado(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": "correo-invalido", "password": "Algo2026!"},
        )
        assert response.status_code == 400


class TestPerfil:
    def test_me_devuelve_el_usuario_del_token(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.get("/api/v1/auth/me", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == ADMIN_EMAIL
        assert "password" not in data

    def test_me_sin_token(self, client: TestClient) -> None:
        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401
        assert response.json()["error"] == "token_invalido"

    def test_me_con_token_malformado(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Bearer esto.no.es.un.jwt"},
        )
        assert response.status_code == 401

    def test_me_con_esquema_incorrecto(self, client: TestClient) -> None:
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": "Basic dXN1YXJpbzpjbGF2ZQ=="},
        )
        assert response.status_code == 401

    def test_token_manipulado_es_rechazado(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        token = admin_headers["Authorization"].split()[1]
        manipulado = token[:-4] + "AAAA"
        response = client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {manipulado}"},
        )
        assert response.status_code == 401


class TestRegistroPublico:
    def test_registro_crea_usuario_con_rol_limitado(
        self, client: TestClient
    ) -> None:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "nombre": "Nuevo Ciudadano",
                "email": "nuevo@partidopolitico.dev",
                "password": "Registro2026!",
            },
        )
        assert response.status_code == 201
        data = response.json()
        assert data["rol"] == "usuario"
        assert data["activo"] is True
        assert "password" not in data

    def test_registro_duplicado(self, client: TestClient) -> None:
        payload = {
            "nombre": "Nuevo Ciudadano",
            "email": "duplicado@partidopolitico.dev",
            "password": "Registro2026!",
        }
        assert client.post("/api/v1/auth/register", json=payload).status_code == 201
        response = client.post("/api/v1/auth/register", json=payload)
        assert response.status_code == 409

    def test_registro_no_permite_elegir_rol_admin(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "nombre": "Intruso",
                "email": "intruso@partidopolitico.dev",
                "password": "Registro2026!",
                "rol": "admin",
            },
        )
        # El campo no existe en el DTO: se ignora o se rechaza, pero nunca
        # debe crear un administrador.
        if response.status_code == 201:
            assert response.json()["rol"] == "usuario"
        else:
            assert response.status_code in {400, 422}

    def test_password_sin_numero_es_rechazada(self, client: TestClient) -> None:
        response = client.post(
            "/api/v1/auth/register",
            json={
                "nombre": "Sin Número",
                "email": "sinnumero@partidopolitico.dev",
                "password": "sololetras",
            },
        )
        assert response.status_code == 400
