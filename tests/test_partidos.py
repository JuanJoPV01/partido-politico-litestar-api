"""Pruebas del CRUD de partidos y de las reglas de negocio."""

from __future__ import annotations

from litestar.testing import TestClient

from tests.conftest import payload_partido


class TestCrearPartido:
    def test_admin_crea_partido(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(),
        )
        assert response.status_code == 201, response.text
        data = response.json()
        assert data["id"] > 0
        assert data["nombre"] == "Alianza de Prueba"
        assert data["numPresidentes"] == 2
        assert data["totalCargos"] == 2 + 3 + 10 + 20 + 5
        assert "createdAt" in data

    def test_usuario_normal_no_puede_crear(
        self, client: TestClient, usuario_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/partidos/",
            headers=usuario_headers,
            json=payload_partido(),
        )
        assert response.status_code == 403
        assert response.json()["error"] == "permiso_denegado"

    def test_sin_token_no_puede_crear(self, client: TestClient) -> None:
        response = client.post("/api/v1/partidos/", json=payload_partido())
        assert response.status_code == 401

    def test_nombre_duplicado_en_el_mismo_pais(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        assert (
            client.post(
                "/api/v1/partidos/", headers=admin_headers, json=payload_partido()
            ).status_code
            == 201
        )
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(presidente="Otro Presidente"),
        )
        assert response.status_code == 409
        assert response.json()["error"] == "conflicto"

    def test_mismo_nombre_en_otro_pais_es_valido(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        assert (
            client.post(
                "/api/v1/partidos/", headers=admin_headers, json=payload_partido()
            ).status_code
            == 201
        )
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(pais="Perú"),
        )
        assert response.status_code == 201

    def test_directivos_repetidos_es_rechazado(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(secretario="Ana María Pérez"),
        )
        assert response.status_code == 400
        assert response.json()["error"] == "regla_negocio"

    def test_cero_presidentes_es_rechazado(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(numPresidentes=0),
        )
        assert response.status_code == 400

    def test_cargos_negativos_es_rechazado(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(numAlcaldes=-5),
        )
        assert response.status_code == 400

    def test_campos_obligatorios_faltantes(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json={"nombre": "Incompleto"},
        )
        assert response.status_code == 400


class TestConsultarPartidos:
    def test_usuario_normal_puede_listar(
        self, client: TestClient, usuario_headers: dict[str, str]
    ) -> None:
        response = client.get("/api/v1/partidos/", headers=usuario_headers)
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0

    def test_paginacion_y_busqueda(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        for indice in range(3):
            response = client.post(
                "/api/v1/partidos/",
                headers=admin_headers,
                json=payload_partido(
                    nombre=f"Partido {indice}",
                    pais=f"Pais {indice}",
                ),
            )
            assert response.status_code == 201, response.text

        response = client.get(
            "/api/v1/partidos/?limit=2&offset=0", headers=admin_headers
        )
        assert response.status_code == 200
        assert len(response.json()["items"]) == 2
        assert response.json()["total"] == 3

        response = client.get(
            "/api/v1/partidos/?buscar=Partido 1", headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["total"] == 1

    def test_filtro_por_pais(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(pais="Colombia"),
        )
        client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(pais="Perú"),
        )
        response = client.get("/api/v1/partidos/?pais=Perú", headers=admin_headers)
        assert response.status_code == 200
        assert response.json()["total"] == 1

    def test_obtener_por_id_inexistente(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.get("/api/v1/partidos/9999", headers=admin_headers)
        assert response.status_code == 404
        assert response.json()["error"] == "no_encontrado"

    def test_estadisticas(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        client.post(
            "/api/v1/partidos/",
            headers=admin_headers,
            json=payload_partido(),
        )
        response = client.get(
            "/api/v1/partidos/estadisticas", headers=admin_headers
        )
        assert response.status_code == 200
        data = response.json()
        assert data["totalPartidos"] == 1
        assert data["totalPresidentes"] == 2
        assert data["totalCargos"] == 40


class TestActualizarEliminar:
    def test_admin_actualiza_partido(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        creado = client.post(
            "/api/v1/partidos/", headers=admin_headers, json=payload_partido()
        ).json()
        response = client.put(
            f"/api/v1/partidos/{creado['id']}",
            headers=admin_headers,
            json=payload_partido(
                nombre="Alianza Renovada",
                numAlcaldes=99,
                presidente="Nuevo Presidente",
            ),
        )
        assert response.status_code == 200
        data = response.json()
        assert data["nombre"] == "Alianza Renovada"
        assert data["numAlcaldes"] == 99
        assert data["totalCargos"] == 2 + 3 + 99 + 20 + 5

    def test_usuario_normal_no_puede_actualizar(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        usuario_headers: dict[str, str],
    ) -> None:
        creado = client.post(
            "/api/v1/partidos/", headers=admin_headers, json=payload_partido()
        ).json()
        response = client.put(
            f"/api/v1/partidos/{creado['id']}",
            headers=usuario_headers,
            json=payload_partido(),
        )
        assert response.status_code == 403

    def test_actualizar_inexistente(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.put(
            "/api/v1/partidos/12345",
            headers=admin_headers,
            json=payload_partido(),
        )
        assert response.status_code == 404

    def test_admin_elimina_partido(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        creado = client.post(
            "/api/v1/partidos/", headers=admin_headers, json=payload_partido()
        ).json()
        response = client.delete(
            f"/api/v1/partidos/{creado['id']}", headers=admin_headers
        )
        assert response.status_code == 200
        assert response.json()["mensaje"] == "Partido eliminado correctamente"
        assert (
            client.get(
                f"/api/v1/partidos/{creado['id']}", headers=admin_headers
            ).status_code
            == 404
        )

    def test_usuario_normal_no_puede_eliminar(
        self,
        client: TestClient,
        admin_headers: dict[str, str],
        usuario_headers: dict[str, str],
    ) -> None:
        creado = client.post(
            "/api/v1/partidos/", headers=admin_headers, json=payload_partido()
        ).json()
        response = client.delete(
            f"/api/v1/partidos/{creado['id']}", headers=usuario_headers
        )
        assert response.status_code == 403

    def test_eliminar_inexistente(
        self, client: TestClient, admin_headers: dict[str, str]
    ) -> None:
        response = client.delete("/api/v1/partidos/12345", headers=admin_headers)
        assert response.status_code == 404
