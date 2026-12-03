"""Casos de uso de gestión de usuarios."""

from __future__ import annotations

from src.application.dto.commands import (
    ActualizarUsuarioCommand,
    CrearUsuarioCommand,
)
from src.application.dto.queries import ListarUsuariosQuery
from src.application.dto.responses import (
    MensajeResponse,
    PaginaUsuariosResponse,
    UsuarioResponse,
)
from src.application.mappers.usuario_mapper import usuario_a_response
from src.domain.constants import RolUsuario
from src.domain.exceptions import (
    ConflictoUnicidad,
    EntidadNoEncontrada,
    ReglaNegocioViolada,
)
from src.domain.models import Usuario
from src.domain.ports.password_hasher import PasswordHasher
from src.domain.ports.usuario_repository import UsuarioRepository
from src.domain.value_objects import PasswordPlano


class UsuarioService:
    def __init__(
        self,
        repositorio: UsuarioRepository,
        hasher: PasswordHasher,
    ) -> None:
        self._repositorio = repositorio
        self._hasher = hasher

    async def crear(self, command: CrearUsuarioCommand) -> UsuarioResponse:
        if await self._repositorio.existe_email(command.email):
            raise ConflictoUnicidad(f"Ya existe un usuario con el correo {command.email}")
        password = PasswordPlano(command.password)
        usuario = Usuario.crear(
            nombre=command.nombre,
            email=command.email,
            password_hash=self._hasher.hashear(password.valor),
            rol=command.rol,
        )
        creado = await self._repositorio.crear(usuario)
        return usuario_a_response(creado)

    async def listar(self, query: ListarUsuariosQuery) -> PaginaUsuariosResponse:
        usuarios, total = await self._repositorio.listar(
            offset=query.offset,
            limit=query.limit,
            buscar=query.buscar,
        )
        return PaginaUsuariosResponse(
            items=[usuario_a_response(usuario) for usuario in usuarios],
            total=total,
            offset=query.offset,
            limit=query.limit,
        )

    async def obtener(self, usuario_id: int) -> UsuarioResponse:
        usuario = await self._repositorio.obtener_por_id(usuario_id)
        if usuario is None:
            raise EntidadNoEncontrada(f"No existe el usuario con id {usuario_id}")
        return usuario_a_response(usuario)

    async def actualizar(
        self,
        usuario_id: int,
        command: ActualizarUsuarioCommand,
        actor_id: int,
    ) -> UsuarioResponse:
        actual = await self._repositorio.obtener_por_id(usuario_id)
        if actual is None:
            raise EntidadNoEncontrada(f"No existe el usuario con id {usuario_id}")

        if command.email is not None and command.email.casefold() != actual.email.casefold():
            if await self._repositorio.existe_email(command.email, excluir_id=usuario_id):
                raise ConflictoUnicidad(
                    f"Ya existe un usuario con el correo {command.email}"
                )

        if actual.id == actor_id:
            if command.activo is False:
                raise ReglaNegocioViolada("No puedes desactivar tu propia cuenta")
            if command.rol is not None and command.rol is not RolUsuario.ADMIN:
                raise ReglaNegocioViolada("No puedes quitarte tu propio rol de administrador")

        pierde_condicion_admin = (
            actual.es_admin
            and actual.activo
            and (
                (command.rol is not None and command.rol is not RolUsuario.ADMIN)
                or command.activo is False
            )
        )
        if pierde_condicion_admin and await self._repositorio.contar_admins_activos() <= 1:
            raise ReglaNegocioViolada(
                "No se puede dejar la aplicación sin al menos un administrador activo"
            )

        password_hash: str | None = None
        if command.password is not None:
            password_hash = self._hasher.hashear(PasswordPlano(command.password).valor)

        actualizado = actual.actualizar(
            nombre=command.nombre,
            email=command.email,
            password_hash=password_hash,
            rol=command.rol,
            activo=command.activo,
        )
        guardado = await self._repositorio.actualizar(actualizado)
        return usuario_a_response(guardado)

    async def eliminar(self, usuario_id: int, actor_id: int) -> MensajeResponse:
        usuario = await self._repositorio.obtener_por_id(usuario_id)
        if usuario is None:
            raise EntidadNoEncontrada(f"No existe el usuario con id {usuario_id}")
        if usuario.id == actor_id:
            raise ReglaNegocioViolada("No puedes eliminar tu propia cuenta")
        if (
            usuario.es_admin
            and usuario.activo
            and await self._repositorio.contar_admins_activos() <= 1
        ):
            raise ReglaNegocioViolada(
                "No se puede eliminar al último administrador activo"
            )
        await self._repositorio.eliminar(usuario_id)
        return MensajeResponse(mensaje="Usuario eliminado correctamente")
