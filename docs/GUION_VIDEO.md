# Guion del video de sustentación — Partido Político API

**Duración mínima:** 10 minutos (objetivo: 11–12 min).
**Formato:** cámara encendida, voz propia, pantalla compartida.
**Audiencia:** docente del curso de Desarrollo Web (Unidad 4, Examen final).

## Resumen de lo que debe mostrar

1. Presentación personal, ejercicio asignado y framework elegido (Litestar).
2. Backend desplegado en internet: URL operativa, health, Swagger/OpenAPI.
3. Inicio de sesión con credenciales del PDF → JWT → uso del token.
4. CRUD completo de usuarios (admin) y de la entidad Partido Político.
5. Una operación permitida y una rechazada por permisos (rol usuario → 403).
6. Recorrido del código: controlador → caso de uso → adaptador de persistencia.
7. Cierre: pruebas, resumen de la entrega.

## Guion por secciones (timings sugeridos)

### 0:00 – 0:40 — Introducción

- Saludo, nombre, universidad/carrera/semestre/asignatura/grupo (datos del PDF).
- Explicar la asignación: backend de partidos políticos con usuarios, JWT y despliegue.
- Decir el framework elegido: **Litestar (Python)**, justificación breve.

### 0:40 – 2:00 — Arquitectura y stack

- Diagrama de capas (hexagonal): dominio / aplicación / adaptadores / entrada REST / utilities.
- Mencionar Pydantic, SQLAlchemy async, JWT HS256, Argon2, Swagger.
- Mostrar el árbol de carpetas del repositorio.

### 2:00 – 4:30 — Backend desplegado y documentación

- Abrir el navegador apuntando al **backend desplegado** (URL pública).
- Mostrar `/health`, `/schema/swagger`, `/schema/openapi.json`.
- Explicar los grupos de endpoints (auth, usuarios, partidos).

### 4:30 – 6:30 — Autenticación y JWT

- Ejecutar `POST /api/v1/auth/login` con las credenciales del PDF.
- Mostrar respuesta con `accessToken`, `tokenType`, `expiresIn`.
- Abrir el token (p.ej. con jwt.io o decodificando payload) y explicar `sub`, `rol`, `exp`.
- Demostrar un endpoint protegido (`GET /api/v1/auth/me` o listados) sin token → 401.
- Mostrar error de token inválido → 401.

### 6:30 – 8:30 — CRUD de usuarios (rol admin)

- `GET /api/v1/users/` con token → lista sin `password`.
- `POST /api/v1/users/` crear usuario → 201, contraseña hasheada.
- `PATCH /api/v1/users/{id}` cambiar datos/rol/estado → 200.
- `DELETE /api/v1/users/{id}` → 200; evitar reglas de auto-protección.

### 8:30 – 10:30 — CRUD de la entidad Partido Político (rol admin)

- `GET /api/v1/partidos/estadisticas`.
- `GET /api/v1/partidos/` listar, buscar/filtrar.
- `POST /api/v1/partidos/` crear con datos → 201; caso de regla violada (nombres repetidos o `numPresidentes=0`) → 400.
- `PUT /api/v1/partidos/{id}` actualizar → 200.
- `DELETE /api/v1/partidos/{id}` → 200.

### 10:30 – 11:30 — Permisos permitido / rechazado

- **Permitido:** usuario con rol `usuario` ejecuta `GET /api/v1/partidos/estadisticas` → 200.
- **Rechazado:** mismo usuario intenta `POST /api/v1/partidos/` → 403 con error `permiso_denegado`.
- Cambiar a la cuenta admin y volver a una operación permitida (crear partido).

### 11:30 – 12:30 — Recorrido del código

- Abrir `PartidosController.crear` → `PartidosController` → `PartidoService.crear`
  → `PartidoPolitico.crear` → validaciones → `PartidoRepository` → `SqlAlchemyPartidoRepository`.
- Señalar en el código: DTO → mapper → caso de uso → puerto → adaptador.
- Señalar en el login: header `Authorization` → `token_service.decodificar` → `usuario_repository.obtener_por_id`.

### 12:30 – 13:00 — Cierre

- Pruebas automatizadas (pytest) y resultado.
- Entregables: GitHub, URL desplegada, Swagger/OpenAPI, Postman, PDF, video.
- Agradecer.

## Tips de grabación

- Resolución 1080p, 30 fps, luz frontal, audio claro (micrófono).
- Mantener la cámara encendida; hablar despacio con pausas.
- Navegar en el navegador: escribir la URL, esperar carga, capturar Swagger.
- Para el CRUD, usar la app cliente web (o Postman): capturar pestañas de pantalla.
- Grabar con audio de fondo opcional; priorizar voz.
- Acortar secciones: nunca mostrar el repo con contraseñas ni credenciales reales.

## Checklist del video (verificación final)

- [ ] Duración ≥ 10:00.
- [ ] Cámara encendida todo el tiempo.
- [ ] Voz propia (sin texto leído).
- [ ] Se ve la app desplegada y operable.
- [ ] Se inicia sesión y se usa el JWT.
- [ ] Se muestra CRUD de usuarios y de la entidad.
- [ ] Se muestra 1 operación permitida y 1 rechazada.
- [ ] Se recorre el código controlador → caso de uso → persistencia.
- [ ] Sube el video a YouTube o Google Drive desde la cuenta institucional.
