# Arquitectura hexagonal — Partido Político API

## Diagrama de capas

```
┌────────────────────────────────────────────────────────────┐
│  ENTRYPOINT: REST v1 (controladores)                         │
│  src/entrypoints/rest/v1/                                   │
│  └─ traduce HTTP → Command/Query y Response                 │
├────────────────────────────────────────────────────────────┤
│  APPLICATION: casos de uso                                 │
│  src/application/services/ + ports + dto/                  │
│  └─ coordina: validar, aplicar reglas, orquestar            │
├────────────────────────────────────────────────────────────┤
│  DOMAIN: entidades y reglas                                 │
│  src/domain/                                                 │
│  └─ entidades puras con sus invariantes                    │
├────────────────────────────────────────────────────────────┤
│  OUTBOUND PORTS (interfaz que el dominio espera)           │
│  src/domain/ports/                                          │
├────────────────────────────────────────────────────────────┤
│  ADAPTERS: implementaciones                                 │
│  src/adapters/outbound/                                     │
│  ├─ persistence/  → SQLAlchemy repository + model + mapper │
│  └─ security/    → Argon2 hasher, JWT service              │
└────────────────────────────────────────────────────────────┘
```

## Recorrido de una petición: crear partido

1. **Controlador** (`PartidosController.crear`) recibe el body con `PartidoCreateRequest`
   (`JSONBody[PartidoCreateRequest]`), construye `CrearPartidoCommand`.
2. **Mapper** (`src/entrypoints/rest/v1/mappers.py`) convierte el DTO en el comando.
3. **Servicio** (`PartidoService.crear`) instancia la entidad `PartidoPolitico.crear(...)`
   (valida value objects y reglas) y pregunta al **puerto** `PartidoRepository`.
4. **Adaptador** (`SqlAlchemyPartidoRepository`) ejecuta el SQL y devuelve la entidad.
5. **Mapper de respuesta** (`partido_a_response`) → `PartidoResponse` con camelCase.

Validaciones:
- Se comprueba unicidad `nombre` + `pais` → `ConflictoUnicidad` (409).
- Se comprueban directivos distintos y `numPresidentes >= 1` → `ReglaNegocioViolada` (400).

## Recorrido: login JWT

1. `AuthController.login` → `AuthService.login(LoginCommand)`.
2. `AuthService` consulta usuario por email, verifica hash con `PasswordHasher`,
   firma token con `TokenService`.
3. En rutas protegidas, `provide_current_user` extrae el token del header
   `Authorization: Bearer <token>`, lo decodifica y carga el usuario → `Usuario`.
4. Se aplica `PermisoDenegado` según el rol.

## Persistencia

- Modelo SQLAlchemy (`src/adapters/outbound/persistence/models.py`) mapea a las tablas
  `usuarios` y `partidos_politicos`.
- Repositorios async (`AsyncSession`) con métodos `crear`, `obtener_por_id`, `listar`,
  `actualizar`, `eliminar`, `existe_nombre_en_pais`, `estadisticas`.
- Mapeo entidad ↔ modelo ↔ DTO.
- `Database` crea el engine y expone la sesión (`asynccontextmanager`).

## Convenciones

- Los DTOs de la API usan nombres en snake_case con alias camelCase (`Pydantic` alias generator).
- Las reglas viven en el dominio; los errores en `src/domain/exceptions.py`.
- Los controladores no conocen SQL ni JWT: reciben dependencias de aplicación.

## Tests

`tests/` cubre dominio, autenticación/JWT y CRUD con `TestClient` de Litestar sobre SQLite temporal.
