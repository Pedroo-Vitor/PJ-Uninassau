from datetime import date

from sqlalchemy import func, not_, or_
from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models.caso import Atividade, Caso, Prazo
from ..models.usuario import PERFIL_ALUNO, PERFIL_ASSISTIDO, Assistido
from .erros import DadosInvalidos
from .visibilidade import filtro_casos_visiveis, obter_caso_visivel

SITUACOES = ("proximos", "concluidos")


def _clausulas_visiveis(usuario) -> list:
    clausulas = [filtro_casos_visiveis(usuario)]
    if usuario.perfil == PERFIL_ASSISTIDO:
        # a pessoa atendida vê eventos (audiências), não os prazos internos das atividades
        clausulas.append(Prazo.atividade_id.is_(None))
    elif usuario.perfil == PERFIL_ALUNO and usuario.aluno is not None:
        clausulas.append(
            or_(
                Prazo.atividade_id.is_(None),
                Prazo.atividade.has(Atividade.aluno_id == usuario.aluno.id),
            )
        )
    return clausulas


def _clausula_situacao(nome: str, hoje: date):
    # Concluído: marcado como concluído, ou evento avulso cuja data já passou.
    concluido = or_(
        Prazo.concluido.is_(True),
        (Prazo.atividade_id.is_(None)) & (Prazo.data < hoje),
    )
    return concluido if nome == "concluidos" else not_(concluido)


def listar_prazos(usuario, caso_id=None, situacao=None, pagina=1, por_pagina=20):
    """Devolve (paginação, contagens)."""
    if situacao and situacao not in SITUACOES:
        raise DadosInvalidos(f"Situação inválida. Use uma destas: {', '.join(SITUACOES)}.")
    if caso_id is not None:
        obter_caso_visivel(usuario, caso_id)

    base = _clausulas_visiveis(usuario)
    if caso_id is not None:
        base.append(Prazo.caso_id == caso_id)
    hoje = date.today()

    contagens = {
        nome: db.session.scalar(
            db.select(func.count(Prazo.id))
            .select_from(Prazo)
            .join(Caso, Prazo.caso_id == Caso.id)
            .where(*base, _clausula_situacao(nome, hoje))
        )
        for nome in SITUACOES
    }
    contagens["todos"] = sum(contagens.values())

    consulta = db.select(Prazo).join(Caso, Prazo.caso_id == Caso.id).where(*base)
    if situacao:
        consulta = consulta.where(_clausula_situacao(situacao, hoje))
    if situacao == "concluidos":
        consulta = consulta.order_by(Prazo.data.desc(), Prazo.id.desc())
    else:
        consulta = consulta.order_by(Prazo.data.asc(), Prazo.hora.asc(), Prazo.id.asc())
    consulta = consulta.options(
        joinedload(Prazo.caso).joinedload(Caso.assistido).joinedload(Assistido.usuario)
    )
    resultado = db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )
    return resultado, contagens