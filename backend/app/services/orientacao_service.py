from datetime import datetime, timedelta

from sqlalchemy import or_
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models.caso import Caso, Orientacao
from ..models.usuario import PERFIL_ALUNO, Aluno, Assistido, Professor
from . import historico
from .erros import Conflito, DadosInvalidos, NaoEncontrado
from .visibilidade import filtro_casos_visiveis, obter_caso_visivel

PERIODOS = ("atuais", "antigos")
# Suposição (o design não define): "atuais" = últimos 365 dias, como nos atendimentos.
DIAS_ORIENTACAO_ATUAL = 365


def _opcoes():
    return (
        selectinload(Orientacao.caso).joinedload(Caso.assistido).joinedload(Assistido.usuario),
        selectinload(Orientacao.caso).selectinload(Caso.alunos).joinedload(Aluno.usuario),
        selectinload(Orientacao.destinatarios).joinedload(Aluno.usuario),
        joinedload(Orientacao.professor).joinedload(Professor.usuario),
    )


def _restricao_aluno(usuario) -> list:
    """O aluno vê as orientações para todos (sem destinatário) e as endereçadas a ele."""
    if usuario.perfil == PERFIL_ALUNO and usuario.aluno is not None:
        return [
            or_(
                ~Orientacao.destinatarios.any(),
                Orientacao.destinatarios.any(Aluno.id == usuario.aluno.id),
            )
        ]
    return []


def listar_orientacoes(usuario, caso_id=None, periodo=None, pagina=1, por_pagina=20):
    if periodo and periodo not in PERIODOS:
        raise DadosInvalidos(f"Período inválido. Use um destes: {', '.join(PERIODOS)}.")
    if caso_id is not None:
        obter_caso_visivel(usuario, caso_id)

    consulta = (
        db.select(Orientacao)
        .join(Caso, Orientacao.caso_id == Caso.id)
        .where(filtro_casos_visiveis(usuario), *_restricao_aluno(usuario))
    )
    if caso_id is not None:
        consulta = consulta.where(Orientacao.caso_id == caso_id)
    if periodo:
        limite = datetime.now() - timedelta(days=DIAS_ORIENTACAO_ATUAL)
        if periodo == "atuais":
            consulta = consulta.where(Orientacao.criado_em >= limite)
        else:
            consulta = consulta.where(Orientacao.criado_em < limite)
    consulta = consulta.options(*_opcoes()).order_by(
        Orientacao.criado_em.desc(), Orientacao.id.desc()
    )
    return db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )


def obter_orientacao(usuario, caso_id, orientacao_id) -> Orientacao:
    caso = obter_caso_visivel(usuario, caso_id)
    orientacao = db.session.scalar(
        db.select(Orientacao).where(
            Orientacao.id == orientacao_id,
            Orientacao.caso_id == caso.id,
            *_restricao_aluno(usuario),
        )
    )
    if orientacao is None:
        raise NaoEncontrado("Orientação não encontrada.")
    return orientacao


def registrar_orientacao(usuario, caso_id, dados) -> Orientacao:
    caso = obter_caso_visivel(usuario, caso_id)  # professor: só caso que supervisiona
    if caso.situacao == "encerrado":
        raise Conflito("Caso encerrado: não é possível registrar orientações.")

    ids = set(dados.get("aluno_ids") or [])
    destinatarios = [a for a in caso.alunos if a.id in ids]
    if len(destinatarios) != len(ids):
        raise DadosInvalidos(
            "Dados inválidos.",
            {"aluno_ids": ["Há aluno que não está vinculado a este caso."]},
        )
    if len(destinatarios) == len(caso.alunos):
        destinatarios = []  # todos marcados = vale para o caso inteiro

    orientacao = Orientacao(
        caso_id=caso.id,
        professor_id=usuario.professor.id,
        titulo=dados["titulo"],
        texto=dados["texto"],
        criado_em=datetime.now(),
        destinatarios=destinatarios,
    )
    db.session.add(orientacao)
    db.session.flush()
    historico.registrar(
        caso.id, usuario.id, "orientacao_registrada", f"Orientação registrada: {dados['titulo']}"
    )
    db.session.commit()
    return orientacao