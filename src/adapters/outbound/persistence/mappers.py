"""Mappers entre modelos ORM y entidades de dominio."""

from __future__ import annotations

from src.adapters.outbound.persistence.models import PartidoModel, UsuarioModel
from src.domain.constants import RolUsuario
from src.domain.models import PartidoPolitico, Usuario


def partido_a_dominio(model: PartidoModel) -> PartidoPolitico:
    return PartidoPolitico(
        id=model.id,
        nombre=model.nombre,
        eslogan=model.eslogan,
        presidente=model.presidente,
        secretario=model.secretario,
        tesorero=model.tesorero,
        pais=model.pais,
        num_presidentes=model.num_presidentes,
        num_gobernadores=model.num_gobernadores,
        num_alcaldes=model.num_alcaldes,
        num_concejales=model.num_concejales,
        num_congresistas=model.num_congresistas,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def partido_a_modelo(partido: PartidoPolitico) -> PartidoModel:
    return PartidoModel(
        id=partido.id,
        nombre=partido.nombre,
        eslogan=partido.eslogan,
        presidente=partido.presidente,
        secretario=partido.secretario,
        tesorero=partido.tesorero,
        pais=partido.pais,
        num_presidentes=partido.num_presidentes,
        num_gobernadores=partido.num_gobernadores,
        num_alcaldes=partido.num_alcaldes,
        num_concejales=partido.num_concejales,
        num_congresistas=partido.num_congresistas,
    )


def aplicar_partido_a_modelo(model: PartidoModel, partido: PartidoPolitico) -> None:
    model.nombre = partido.nombre
    model.eslogan = partido.eslogan
    model.presidente = partido.presidente
    model.secretario = partido.secretario
    model.tesorero = partido.tesorero
    model.pais = partido.pais
    model.num_presidentes = partido.num_presidentes
    model.num_gobernadores = partido.num_gobernadores
    model.num_alcaldes = partido.num_alcaldes
    model.num_concejales = partido.num_concejales
    model.num_congresistas = partido.num_congresistas


def usuario_a_dominio(model: UsuarioModel) -> Usuario:
    return Usuario(
        id=model.id,
        nombre=model.nombre,
        email=model.email,
        password_hash=model.password_hash,
        rol=RolUsuario(model.rol),
        activo=model.activo,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def usuario_a_modelo(usuario: Usuario) -> UsuarioModel:
    return UsuarioModel(
        id=usuario.id,
        nombre=usuario.nombre,
        email=usuario.email,
        password_hash=usuario.password_hash,
        rol=usuario.rol.value,
        activo=usuario.activo,
    )


def aplicar_usuario_a_modelo(model: UsuarioModel, usuario: Usuario) -> None:
    model.nombre = usuario.nombre
    model.email = usuario.email
    model.password_hash = usuario.password_hash
    model.rol = usuario.rol.value
    model.activo = usuario.activo
