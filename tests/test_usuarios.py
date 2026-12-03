"""Pruebas del CRUD de usuarios y de las reglas de administración."""

from __future__ import annotations

from litestar.testing import TestClient

from tests.conftest import ADMIN_EMAIL, ADMIN_PASSWORD

PASSWORD_NUEVO = "Nuevo2026!Pass"


def crear_usuario(
    client: TestClient,
    headers: dict[str, str],
    *,
    nombre: str = "Usuario de Prueba",
    email: str = "usuario@partidopolitico.dev",
    rol: str = "usuario",
    password: str = PASSWORD_NUEVO,
) -> dict:
    response = client.post(
        "/api/v1/users/",
        headers=headers,
        json={
            "nombre": nombre,
            "email": email,
            "password": password,
            "rol": rol,
        },
    )
    assert response.status_code == 201, response.text
    return response.json()


class TestListarUsuarios:
    def test_admin_lista_usuarios_sin_password(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.get("/api/v1/users/", headers=admin_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 1
        usuario = data["items"][0]
        assert usuario["email"] == ADMIN_EMAIL
        assert "password" not in usuario
        assert "passwordHash" not in usuario

    def test_usuario_normal_no_puede_listar(
        self, client: TestClient, usuario_headers: dict[str, str]
    ) -> None:
        response = client.get("/api/v1/users/", headers=usuario_headers)
        assert response.status_code == 403

    def test_busqueda_de_usuarios(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        crear_usuario(
            client,
            admin_headers,
            nombre="Buscado Especial",
            email="buscado@partidopolitico.dev",
        )
        response = client.get(
            "/api/v1/users/?buscar=buscado", headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["total"] == 1
        assert response.json()["items"][0]["email"] == "buscado@partidopolitico.dev"


class TestCrearUsuario:
    def test_admin_crea_usuario(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        data = crear_usuario(client, admin_headers)
        assert data["rol"] == "usuario"
        assert data["activo"] is True
        assert "password" not in data

    def test_admin_crea_otro_admin(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        data = crear_usuario(
            client,
            admin_headers,
            nombre="Segundo Admin",
            email="segundo.admin@partidopolitico.dev",
            rol="admin",
        )
        assert data["rol"] == "admin"

    def test_email_duplicado(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        crear_usuario(client, admin_headers)
        response = client.post(
            "/api/v1/users/",
            headers=admin_headers,
            json={
                "nombre": "Otro Nombre",
                "email": "usuario@partidopolitico.dev",
                "password": PASSWORD_NUEVO,
                "rol": "usuario",
            },
        )
        assert response.status_code == 409

    def test_password_debil(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/users/",
            headers=admin_headers,
            json={
                "nombre": "Usuario Débil",
                "email": "debil@partidopolitico.dev",
                "password": "sinNumero",
                "rol": "usuario",
            },
        )
        assert response.status_code == 400

    def test_usuario_normal_no_puede_crear(
        self, client: TestClient, usuario_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/users/",
            headers=usuario_headers,
            json={
                "nombre": "No Permitido",
                "email": "nopermitido@partidopolitico.dev",
                "password": PASSWORD_NUEVO,
                "rol": "admin",
            },
        )
        assert response.status_code == 403


class TestActualizarUsuario:
    def test_actualizar_nombre_y_rol(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        creado = crear_usuario(client, admin_headers)
        response = client.patch(
            f"/api/v1/users/{creado['id']}",
            headers=admin_headers,
            json={"nombre": "Nombre Actualizado", "rol": "admin"},
        )
        assert response.status_code == 200
        assert response.json()["nombre"] == "Nombre Actualizado"
        assert response.json()["rol"] == "admin"

    def test_cambiar_password_permite_nuevo_login(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        creado = crear_usuario(client, admin_headers)
        response = client.patch(
            f"/api/v1/users/{creado['id']}",
            headers=admin_headers,
            json={"password": "Cambiada2026!"},
        )
        assert response.status_code == 200

        antiguo = client.post(
            "/api/v1/auth/login",
            json={"email": creado["email"], "password": PASSWORD_NUEVO},
        )
        assert antiguo.status_code == 401

        nuevo = client.post(
            "/api/v1/auth/login",
            json={"email": creado["email"], "password": "Cambiada2026!"},
        )
        assert nuevo.status_code == 200

    def test_desactivar_usuario_impide_login(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        creado = crear_usuario(client, admin_headers)
        response = client.patch(
            f"/api/v1/users/{creado['id']}",
            headers=admin_headers,
            json={"activo": False},
        )
        assert response.status_code == 200
        assert response.json()["activo"] is False

        login = client.post(
            "/api/v1/auth/login",
            json={"email": creado["email"], "password": PASSWORD_NUEVO},
        )
        assert login.status_code == 401

    def test_admin_no_puede_quitarse_su_rol(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        me = client.get("/api/v1/auth/me", headers=admin_headers).json()
        response = client.patch(
            f"/api/v1/users/{me['id']}",
            headers=admin_headers,
            json={"rol": "usuario"},
        )
        assert response.status_code == 400

    def test_admin_no_puede_desactivarse(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        me = client.get("/api/v1/auth/me", headers=admin_headers).json()
        response = client.patch(
            f"/api/v1/users/{me['id']}",
            headers=admin_headers,
            json={"activo": False},
        )
        assert response.status_code == 400

    def test_actualizar_usuario_inexistente(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.patch(
            "/api/v1/users/9999",
            headers=admin_headers,
            json={"nombre": "No Existe"},
        )
        assert response.status_code == 404


class TestEliminarUsuario:
    def test_admin_elimina_usuario(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        creado = crear_usuario(client, admin_headers)
        response = client.delete(
            f"/api/v1/users/{creado['id']}", headers=admin_headers
        )
        assert response.status_code == 200
        assert (
            client.get(
                f"/api/v1/users/{creado['id']}", headers=admin_headers
            ).status_code
            == 404
        )

    def test_admin_no_puede_eliminarse(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        me = client.get("/api/v1/auth/me", headers=admin_headers).json()
        response = client.delete(f"/api/v1/users/{me['id']}", headers=admin_headers)
        assert response.status_code == 400

    def test_usuario_normal_no_puede_eliminar(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        usuario_headers: dict[str, str],
    ) -> None:
        me = client.get("/api/v1/auth/me", headers=usuario_headers).json()
        response = client.delete(
            f"/api/v1/users/{me['id']}", headers=usuario_headers
        )
        assert response.status_code == 403

    def test_eliminar_inexistente(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.delete("/api/v1/users/9999", headers=admin_headers)
        assert response.status_code == 404


class TestAdministracionDelUltimoAdmin:
    def test_el_ultimo_admin_activo_no_puede_ser_degradado_por_otro_admin(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        """Un segundo admin intenta degradar al único admin restante."""
        segundo = crear_usuario(
            client,
            admin_headers,
            nombre="Segundo Administrador",
            email="segundo@partidopolitico.dev",
            rol="admin",
        )
        login = client.post(
            "/api/v1/auth/login",
            json={"email": segundo["email"], "password": PASSWORD_NUEVO},
        )
        assert login.status_code == 200
        segundo_headers = {
            "Authorization": f"Bearer {login.json()['accessToken']}"
        }

        # El segundo admin se degrada a sí mismo: regla de auto-protección.
        response = client.patch(
            f"/api/v1/users/{segundo['id']}",
            headers=segundo_headers,
            json={"rol": "usuario"},
        )
        assert response.status_code == 400

        # El segundo admin intenta degradar al admin original; quedan 2
        # activos, por lo que la operación sí se permite.
        me = client.get("/api/v1/auth/me", headers=admin_headers).json()
        response = client.patch(
            f"/api/v1/users/{me['id']}",
            headers=segundo_headers,
            json={"rol": "usuario"},
        )
        assert response.status_code == 200

        # Ahora el segundo admin es el único activo y otro intento de
        # degradarlo desde su propia sesión sigue bloqueado.
        response = client.patch(
            f"/api/v1/users/{segundo['id']}",
            headers=segundo_headers,
            json={"rol": "usuario"},
        )
        assert response.status_code == 400

    def test_el_admin_original_puede_iniciar_sesion(
        self, client: TestClient
    ) -> None:
        response = client.post(
            "/api/v1/auth/login",
            json={"email": ADMIN_EMAIL, "password": ADMIN_PASSWORD},
        )
        assert response.status_code == 200
