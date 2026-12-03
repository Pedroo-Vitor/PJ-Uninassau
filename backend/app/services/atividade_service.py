from datetime import date, datetime, timedelta

from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models.caso import Atividade, Caso, Orientacao, Prazo
from ..models.usuario import PERFIL_ALUNO, Aluno, Assistido, Professor
from . import historico
from .erros import Conflito, DadosInvalidos, NaoEncontrado
from .visibilidade import filtro_casos_visiveis, obter_caso_visivel

FILTROS = ("no_prazo", "entregue", "fora_do_prazo")  # os três juntos cobrem todos os status
# Filtro extra do professor: entregues esperando avaliação. Fica fora da soma de "todos".
FILTRO_PARA_CORRIGIR = "para_corrigir"
STATUS_ABERTOS = ("pendente", "revisao")  # ainda dependem do aluno
LIMITE_DESFAZER_ENTREGA = timedelta(hours=24)


# --- Regras de "situação" (a mesma regra em Python e em SQL; mantenha as duas juntas) ---

def situacao_prazo(atividade, hoje=None) -> str:
    hoje = hoje or date.today()
    if atividade.status not in STATUS_ABERTOS:
        return "entregue"
    if atividade.prazo is not None and atividade.prazo < hoje:
        return "fora_do_prazo"
    return "no_prazo"


def _clausula_filtro(nome: str, hoje: date):
    abertas = Atividade.status.in_(STATUS_ABERTOS)
    if nome == FILTRO_PARA_CORRIGIR:
        return Atividade.status == "entregue"
    if nome == "entregue":
        return Atividade.status.in_(("entregue", "validada"))
    if nome == "fora_do_prazo":
        return abertas & (Atividade.prazo < hoje)
    return abertas & or_(Atividade.prazo.is_(None), Atividade.prazo >= hoje)  # no_prazo


def pode_desfazer_entrega(atividade) -> bool:
    return (
        atividade.status == "entregue"
        and atividade.entregue_em is not None
        and datetime.now() - atividade.entregue_em <= LIMITE_DESFAZER_ENTREGA
    )


# --- Visibilidade ---------------------------------------------------------------

def _restricao_aluno(usuario) -> list:
    """O aluno só enxerga as atividades atribuídas a ele (mesmo em caso com vários alunos)."""
    if usuario.perfil == PERFIL_ALUNO and usuario.aluno is not None:
        return [Atividade.aluno_id == usuario.aluno.id]
    return []


def obter_atividade(usuario, caso_id, atividade_id) -> Atividade:
    caso = obter_caso_visivel(usuario, caso_id)  # 404 se o caso não é visível
    atividade = db.session.scalar(
        db.select(Atividade).where(
            Atividade.id == atividade_id,
            Atividade.caso_id == caso.id,
            *_restricao_aluno(usuario),
        )
    )
    if atividade is None:
        raise NaoEncontrado("Atividade não encontrada.")
    return atividade


# --- Consultas ------------------------------------------------------------------

def listar_atividades(usuario, caso_id=None, filtro=None, pagina=1, por_pagina=20):
    """Devolve (paginação, contagens). As contagens ignoram o filtro escolhido,
    para os botões "Todas (3) / No prazo (1)..." continuarem fixos."""
    validos = (*FILTROS, FILTRO_PARA_CORRIGIR)
    if filtro and filtro not in validos:
        raise DadosInvalidos(f"Filtro inválido. Use um destes: {', '.join(validos)}.")
    if caso_id is not None:
        obter_caso_visivel(usuario, caso_id)

    base = [filtro_casos_visiveis(usuario), *_restricao_aluno(usuario)]
    if caso_id is not None:
        base.append(Atividade.caso_id == caso_id)
    hoje = date.today()

    contagens = {
        nome: db.session.scalar(
            db.select(func.count(Atividade.id))
            .select_from(Atividade)
            .join(Caso, Atividade.caso_id == Caso.id)
            .where(*base, _clausula_filtro(nome, hoje))
        )
        for nome in validos
    }
    contagens["todos"] = sum(contagens[nome] for nome in FILTROS)  # os três filtros cobrem todos os status

    consulta = (
        db.select(Atividade).join(Caso, Atividade.caso_id == Caso.id).where(*base)
    )
    if filtro:
        consulta = consulta.where(_clausula_filtro(filtro, hoje))
    consulta = consulta.options(
        selectinload(Atividade.caso).joinedload(Caso.assistido).joinedload(Assistido.usuario),
        joinedload(Atividade.professor).joinedload(Professor.usuario),
        joinedload(Atividade.aluno).joinedload(Aluno.usuario),
    ).order_by(Atividade.prazo.desc(), Atividade.id.desc())
    resultado = db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )
    return resultado, contagens


# --- Ações ----------------------------------------------------------------------

def _marcar_prazo(atividade, concluido: bool) -> None:
    for prazo in atividade.prazos:
        prazo.concluido = concluido


def criar_atividade(usuario, caso_id, dados) -> Atividade:
    """Professor define a atividade. O prazo nasce junto (RF09)."""
    caso = obter_caso_visivel(usuario, caso_id)  # professor: só caso que supervisiona
    if caso.situacao == "encerrado":
        raise Conflito("Caso encerrado: não é possível definir novas atividades.")
    aluno = next((a for a in caso.alunos if a.id == dados["aluno_id"]), None)
    if aluno is None:
        raise DadosInvalidos(
            "Dados inválidos.",
            {"aluno_id": ["O aluno informado não está vinculado a este caso."]},
        )

    atividade = Atividade(
        caso_id=caso.id,
        aluno_id=aluno.id,
        professor_id=usuario.professor.id,
        titulo=dados["titulo"],
        descricao=dados["descricao"],
        observacao=dados.get("observacao") or None,
        prazo=dados["prazo"],
        status="pendente",
    )
    db.session.add(atividade)
    db.session.flush()
    db.session.add(
        Prazo(
            caso_id=caso.id, atividade_id=atividade.id,
            descricao=f"Entrega: {atividade.titulo}", data=atividade.prazo,
        )
    )
    historico.registrar(
        caso.id, usuario.id, "atividade_criada", f"Atividade criada: {atividade.titulo}"
    )
    db.session.commit()
    return atividade


def entregar_atividade(usuario, caso_id, atividade_id, dados) -> Atividade:
    atividade = obter_atividade(usuario, caso_id, atividade_id)  # só a atividade do próprio aluno
    if atividade.caso.situacao == "encerrado":
        raise Conflito("Caso encerrado: não é possível entregar atividades.")
    if atividade.status not in STATUS_ABERTOS:
        raise Conflito("Esta atividade já foi entregue.")

    atividade.resposta = dados["resposta"]
    atividade.status = "entregue"
    atividade.entregue_em = datetime.now()
    atividade.validada_em = None
    _marcar_prazo(atividade, True)
    historico.registrar(
        atividade.caso_id, usuario.id, "atividade_entregue",
        f"Atividade entregue: {atividade.titulo}",
    )
    db.session.commit()
    return atividade


def desfazer_entrega(usuario, caso_id, atividade_id) -> Atividade:
    atividade = obter_atividade(usuario, caso_id, atividade_id)
    if atividade.status != "entregue":
        raise Conflito("Só é possível desfazer a entrega de uma atividade entregue e ainda não avaliada.")
    if not pode_desfazer_entrega(atividade):
        raise Conflito("O prazo de 24 horas para desfazer a entrega já passou.")

    atividade.status = "pendente"
    atividade.entregue_em = None  # a resposta fica guardada para o aluno editar
    _marcar_prazo(atividade, False)
    historico.registrar(
        atividade.caso_id, usuario.id, "entrega_desfeita",
        f"Entrega desfeita: {atividade.titulo}",
    )
    db.session.commit()
    return atividade


def validar_atividade(usuario, caso_id, atividade_id, dados) -> Atividade:
    """Professor valida ou devolve para revisão. A devolução gera uma Orientação."""
    atividade = obter_atividade(usuario, caso_id, atividade_id)  # professor: só do caso dele
    if atividade.status != "entregue":
        raise Conflito("Só é possível avaliar atividades que foram entregues.")

    agora = datetime.now()
    if dados["resultado"] == "validada":
        atividade.status = "validada"
        atividade.validada_em = agora
        historico.registrar(
            atividade.caso_id, usuario.id, "atividade_validada",
            f"Atividade validada: {atividade.titulo}",
        )
    else:
        atividade.status = "revisao"
        atividade.entregue_em = None
        atividade.validada_em = None
        novo_prazo = dados.get("novo_prazo")
        if novo_prazo:
            atividade.prazo = novo_prazo
            for prazo in atividade.prazos:
                prazo.data = novo_prazo
        _marcar_prazo(atividade, False)
        db.session.add(
            Orientacao(
                caso_id=atividade.caso_id,
                professor_id=usuario.professor.id,
                titulo=f"Revisar: {atividade.titulo}"[:150],
                texto=dados["comentario"],
                criado_em=agora,
                destinatarios=[atividade.aluno],  # só quem fez a atividade
            )
        )
        historico.registrar(
            atividade.caso_id, usuario.id, "atividade_devolvida",
            f"Atividade devolvida para revisão: {atividade.titulo}",
        )
    db.session.commit()
    return atividade