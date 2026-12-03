"""Números da tela inicial do professor (e da gestão) e alunos vinculados (RF-08)."""
from sqlalchemy import func
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models.caso import SITUACOES_CASO, Atividade, Caso, caso_aluno
from ..models.usuario import Aluno, Usuario
from .visibilidade import filtro_casos_visiveis


def _ids_alunos_vinculados(usuario):
    """Subconsulta: alunos vinculados a algum caso que o usuário enxerga."""
    return (
        db.select(caso_aluno.c.aluno_id)
        .join(Caso, Caso.id == caso_aluno.c.caso_id)
        .where(filtro_casos_visiveis(usuario))
    )


def painel(usuario) -> dict:
    visiveis = filtro_casos_visiveis(usuario)
    por_situacao = dict(
        db.session.execute(
            db.select(Caso.situacao, func.count(Caso.id)).where(visiveis).group_by(Caso.situacao)
        ).all()
    )
    casos = {"todos": sum(por_situacao.values())}
    casos.update({s: por_situacao.get(s, 0) for s in SITUACOES_CASO})

    alunos = db.session.scalar(
        db.select(func.count(Aluno.id)).where(Aluno.id.in_(_ids_alunos_vinculados(usuario)))
    )
    para_corrigir = db.session.scalar(
        db.select(func.count(Atividade.id))
        .select_from(Atividade)
        .join(Caso, Atividade.caso_id == Caso.id)
        .where(visiveis, Atividade.status == "entregue")
    )
    return {"casos": casos, "alunos_vinculados": alunos, "atividades_para_corrigir": para_corrigir}


def listar_alunos_vinculados(usuario) -> list[dict]:
    """Cada aluno com os casos dele que o usuário enxerga (o professor não vê os demais)."""
    ids_casos = set(db.session.scalars(db.select(Caso.id).where(filtro_casos_visiveis(usuario))))
    alunos = db.session.scalars(
        db.select(Aluno)
        .join(Usuario, Aluno.usuario_id == Usuario.id)
        .where(Aluno.id.in_(_ids_alunos_vinculados(usuario)))
        .options(joinedload(Aluno.usuario), selectinload(Aluno.casos))
        .order_by(Usuario.nome, Aluno.id)
    ).all()
    return [
        {
            "id": a.id,
            "nome": a.usuario.nome,
            "matricula": a.matricula,
            "periodo": a.periodo,
            "telefone": a.telefone,
            "casos": [
                {"id": c.id, "titulo": c.titulo, "situacao": c.situacao}
                for c in sorted(a.casos, key=lambda c: c.id)
                if c.id in ids_casos
            ],
        }
        for a in alunos
    ]