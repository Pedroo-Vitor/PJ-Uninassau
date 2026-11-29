from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models.caso import SITUACOES_CASO, Caso
from ..models.usuario import Aluno, Assistido, Professor, Usuario
from .erros import DadosInvalidos
from .visibilidade import filtro_casos_visiveis


def listar_casos(usuario, situacao=None, q="", pagina=1, por_pagina=20):
    """Devolve (paginação, contagens). As contagens ignoram o filtro de situação,
    para os chips "Todos (3) / Em andamento (1)..." continuarem fixos."""
    if situacao and situacao not in SITUACOES_CASO:
        raise DadosInvalidos(f"Situação inválida. Use uma destas: {', '.join(SITUACOES_CASO)}.")

    filtros = [filtro_casos_visiveis(usuario)]
    if q:
        filtros.append(
            or_(
                Caso.titulo.icontains(q, autoescape=True),
                Caso.numero_processo.icontains(q, autoescape=True),
                Caso.assistido.has(
                    Assistido.usuario.has(Usuario.nome.icontains(q, autoescape=True))
                ),
            )
        )

    linhas = db.session.execute(
        db.select(Caso.situacao, func.count(Caso.id)).where(*filtros).group_by(Caso.situacao)
    ).all()
    por_situacao = dict(linhas)
    contagens = {"todos": sum(por_situacao.values())}
    contagens.update({s: por_situacao.get(s, 0) for s in SITUACOES_CASO})

    consulta = db.select(Caso).where(*filtros)
    if situacao:
        consulta = consulta.where(Caso.situacao == situacao)
    consulta = consulta.options(
        joinedload(Caso.assistido).joinedload(Assistido.usuario),
        joinedload(Caso.professor).joinedload(Professor.usuario),
        selectinload(Caso.alunos).joinedload(Aluno.usuario),
    ).order_by(Caso.data_abertura.desc(), Caso.id.desc())

    resultado = db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )
    return resultado, contagens