# Backend API — Partido Político

Backend REST desarrollado con **Litestar** y **arquitectura hexagonal**, que gestiona el CRUD de la entidad
**Partido Político** (`nombre`, `eslogan`, `presidente`, `secretario`, `tesorero`, `pais` y los contadores de cargos)
junto con un **CRUD de usuarios** y autenticación con **JWT**.

## Stack tecnológico

- **Framework:** [Litestar](https://litestar.io/) 2.25
- **Lenguaje:** Python 3.13
- **Base de datos:** SQLAlchemy async (SQLite local → PostgreSQL en producción, p.ej. Neon)
- **Seguridad:** JWT HS256 (PyJWT), hashes Argon2 (pwdlib), validación de tokens y control de roles
- **Documentación:** OpenAPI 3 / Swagger + Redoc (`/schema`)

## Arquitectura hexagonal

El código está organizado en capas concéntricas, sin acoplarse al framework:

```
src/
├── domain/            # Entidades, value objects, excepciones, puertos de salida (interfaces)
├── application/       # Casos de uso, DTOs de entrada/salida, servicios de aplicación, puertos de entrada
├── adapters/          # Implementaciones de los puertos: SQL (repository, model, mapper), seguridad (JWT, Argon2)
├── entrypoints/       # REST v1 (controladores, mappers, dependencias, handlers) + cliente web estático
├── config.py          # Configuración por variables de entorno
└── main.py            # Punto de entrada Uvicorn
```

Flujo típico de una operación (por ejemplo, crear un partido):

```
Controlador REST → Mapper → Caso de uso (service) → Entidad de dominio → Validaciones de negocio
    → Puerto de repositorio (interfaz) → Adaptador SQLAlchemy → Base de datos
```

## Instalación local

```bash
git clone <URL_DEL_REPOSITORIO>
cd partido-politico-api

python -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate en Windows
pip install -r requirements.txt
cp .env.example .env              # completar valores locales

uvicorn src.main:app --reload --host 127.0.0.1 --port 8000
```

- **API:** <http://127.0.0.1:8000>
- **Swagger:** <http://127.0.0.1:8000/schema/swagger>
- **Redoc:** <http://127.0.0.1:8000/schema/redoc>
- **OpenAPI JSON:** <http://127.0.0.1:8000/schema/openapi.json>
- **Health:** <http://127.0.0.1:8000/health>
- **Cliente web:** <http://127.0.0.1:8000/>

## Variables de entorno

Configuración central en `src/config.py` (`Settings`). El archivo `.env` es local y no se versiona.

| Variable | Descripción | Default |
| --- | --- | --- |
| `ENVIRONMENT` | `development` \| `test` \| `production` | `development` |
| `DEBUG` | Habilita logs detallados | `false` |
| `DATABASE_URL` | URL de conexión SQL (async) | `sqlite+aiosqlite:///./partidos.db` |
| `DATABASE_ECHO` | Verbosidad SQL | `false` |
| `JWT_SECRET` | Secreto HS256 (mín. 32 caracteres) | – |
| `JWT_ALGORITHM` | Algoritmo JWT | `HS256` |
| `JWT_ISSUER` | Emisor del token | `partido-politico-api` |
| `JWT_AUDIENCE` | Audiencia del token | `partido-politico-client` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Validez del access token | `120` |
| `ADMIN_EMAIL` | Correo del administrador inicial | – |
| `ADMIN_PASSWORD` | Contraseña del administrador inicial | – |
| `ADMIN_NOMBRE` | Nombre visible del administrador | `Administrador General` |
| `SEED_DEMO` | Carga partidos de demostración | `true` |
| `CORS_ORIGINS` | Orígenes permitidos (coma separados) | `*` |

## Endpoints

| Método | Ruta | Auth | Descripción | Rol |
| --- | --- | --- | --- | --- |
| `POST` | `/api/v1/auth/login` | No | Inicia sesión y devuelve JWT | – |
| `POST` | `/api/v1/auth/register` | No | Registro público (siempre `usuario`) | – |
| `GET` | `/api/v1/auth/me` | Bearer | Perfil del usuario autenticado | cualquiera |
| `GET` | `/api/v1/users/` | Bearer | Listar usuarios (paginado, `buscar`) | admin |
| `POST` | `/api/v1/users/` | Bearer | Crear usuario | admin |
| `GET` | `/api/v1/users/{id}` | Bearer | Consultar usuario | admin |
| `PATCH` | `/api/v1/users/{id}` | Bearer | Actualizar usuario | admin |
| `DELETE` | `/api/v1/users/{id}` | Bearer | Eliminar usuario | admin |
| `GET` | `/api/v1/partidos/` | Bearer | Listar partidos (paginado, `buscar`, `pais`) | cualquiera |
| `GET` | `/api/v1/partidos/estadisticas` | Bearer | Estadísticas agregadas de cargos | cualquiera |
| `POST` | `/api/v1/partidos/` | Bearer | Crear partido | admin |
| `GET` | `/api/v1/partidos/{id}` | Bearer | Consultar partido | cualquiera |
| `PUT` | `/api/v1/partidos/{id}` | Bearer | Actualizar partido | admin |
| `DELETE` | `/api/v1/partidos/{id}` | Bearer | Eliminar partido | admin |
| `GET` | `/health` | No | Estado del servicio | – |

### Uso del JWT

```
POST /api/v1/auth/login
{ "email": "...", "password": "..." }

→ { "accessToken": "...", "tokenType": "bearer", "expiresIn": 7200, "usuario": { ... } }
```

Luego:

```
Authorization: Bearer <accessToken>
```

## Reglas de negocio

- El **nombre del partido es único por país** (conflicto `409` si ya existe).
- **Presidente, secretario y tesorero deben ser personas distintas** (conflicto `400` con error `regla_negocio`).
- El partido debe registrar **al menos un presidente** (`numPresidentes >= 1`).
- Todos los contadores de cargos son **enteros no negativos** (`num*_*` en `[0, 100000]`).
- Las contraseñas se almacenan con **Argon2** y nunca se devuelven en las respuestas.
- No se puede dejar la aplicación sin **al menos un administrador activo**.
- Un usuario no puede eliminarse a sí mismo ni quitarse el rol de administrador.
- El registro público siempre crea cuentas con rol `usuario`.

## Pruebas

```bash
pip install -r requirements-dev.txt
pytest
```

## Despliegue

- **Backend en producción:** https://partido-politico-api-litestar.onrender.com
  - Swagger: https://partido-politico-api-litestar.onrender.com/schema/swagger
  - OpenAPI: https://partido-politico-api-litestar.onrender.com/schema/openapi.json
  - Health: https://partido-politico-api-litestar.onrender.com/health
- Base de datos en producción: PostgreSQL (Neon).
- Servicio web: Render (Docker) con `render.yaml`.
- Variables secretas (`JWT_SECRET`, `ADMIN_PASSWORD`) gestionadas por el proveedor.
- Colección Postman: `postman/PartidoPolitico.postman_collection.json`

## Licencia / entrega académica

Este proyecto se entrega como evidencia para el examen de **Desarrollo Web — Unidad 4 — Examen final**.
