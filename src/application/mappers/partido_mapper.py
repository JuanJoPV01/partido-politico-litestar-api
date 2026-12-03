from __future__ import annotations

from src.application.dto.responses import PartidoResponse
from src.domain.models import PartidoPolitico


def partido_a_response(partido: PartidoPolitico) -> PartidoResponse:
    if partido.id is None:
        raise ValueError("No se puede mapear un partido sin id")
    return PartidoResponse(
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
        total_cargos=partido.total_cargos,
        created_at=partido.created_at,
        updated_at=partido.updated_at,
    )
