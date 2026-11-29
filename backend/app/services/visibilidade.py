"""Visibilidade por perfil (RN-02 e RN-03). Todos os endpoints de caso passam por aqui."""
from sqlalchemy import false, true

from ..extensions import db
from ..models.caso import Caso
from ..models.usuario import (
    PERFIL_ALUNO,
    PERFIL_ASSISTIDO,
    PERFIL_GESTAO,
    PERFIL_PROFESSOR,
    Aluno,
    Usuario,
)
from .erros import NaoEncontrado


def filtro_casos_visiveis(usuario: Usuario):
    """Cláusula SQL com os casos que o usuário pode ver."""
    if usuario.perfil == PERFIL_GESTAO:
        return true()
    if usuario.perfil == PERFIL_ASSISTIDO and usuario.assistido is not None:
        return Caso.assistido_id == usuario.assistido.id
    if usuario.perfil == PERFIL_ALUNO and usuario.aluno is not None:
        return Caso.alunos.any(Aluno.id == usuario.aluno.id)
    if usuario.perfil == PERFIL_PROFESSOR and usuario.professor is not None:
        return Caso.professor_id == usuario.professor.id
    return false()  # perfil sem linha de cadastro: não vê nada


def obter_caso_visivel(usuario: Usuario, caso_id: int) -> Caso:
    """404 também para caso de outra pessoa, para não revelar que ele existe."""
    caso = db.session.scalar(
        db.select(Caso).where(Caso.id == caso_id, filtro_casos_visiveis(usuario))
    )
    if caso is None:
        raise NaoEncontrado("Caso não encontrado.")
    return caso