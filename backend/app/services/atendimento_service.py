from datetime import datetime, time, timedelta

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models.caso import SITUACOES_CASO, Atendimento, Caso
from ..models.usuario import PERFIL_ALUNO, Assistido
from . import historico
from .erros import Conflito, DadosInvalidos, NaoEncontrado
from .visibilidade import obter_caso_visivel

PERIODOS = ("atuais", "antigos")
# Suposição (o design não define): "atuais" = últimos 365 dias. Mude só aqui.
DIAS_ATENDIMENTO_ATUAL = 365


def listar_atendimentos(usuario, caso_id, periodo=None, pagina=1, por_pagina=20):
    caso = obter_caso_visivel(usuario, caso_id)
    if periodo and periodo not in PERIODOS:
        raise DadosInvalidos(f"Período inválido. Use um destes: {', '.join(PERIODOS)}.")

    consulta = db.select(Atendimento).where(Atendimento.caso_id == caso.id)
    if periodo:
        limite = datetime.now() - timedelta(days=DIAS_ATENDIMENTO_ATUAL)
        if periodo == "atuais":
            consulta = consulta.where(Atendimento.data_hora >= limite)
        else:
            consulta = consulta.where(Atendimento.data_hora < limite)
    consulta = consulta.options(joinedload(Atendimento.registrado_por)).order_by(
        Atendimento.data_hora.desc(), Atendimento.id.desc()
    )
    return db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )


def obter_atendimento(usuario, caso_id, atendimento_id) -> Atendimento:
    caso = obter_caso_visivel(usuario, caso_id)
    atendimento = db.session.scalar(
        db.select(Atendimento).where(
            Atendimento.id == atendimento_id, Atendimento.caso_id == caso.id
        )
    )
    if atendimento is None:
        raise NaoEncontrado("Atendimento não encontrado.")
    return atendimento


def registrar_atendimento(usuario, caso_id, dados) -> Atendimento:
    """Aluno vinculado ou professor do caso registra um atendimento (RF-08).
    A visibilidade já garante o vínculo de cada um."""
    caso = obter_caso_visivel(usuario, caso_id)
    if caso.situacao == "encerrado":
        raise Conflito("Caso encerrado: não é possível registrar novos atendimentos.")

    atendimento = Atendimento(
        caso_id=caso.id,
        assistido_id=caso.assistido_id,
        aluno_id=usuario.aluno.id if usuario.perfil == PERFIL_ALUNO else None,
        registrado_por_id=usuario.id,
        **_campos(dados),
    )
    db.session.add(atendimento)
    db.session.flush()
    # Mesma transação do atendimento: se der erro, nenhum dos dois é gravado.
    historico.registrar(
        caso.id, usuario.id, "atendimento_registrado",
        f"Atendimento registrado: {dados['assunto']}",
    )
    db.session.commit()
    return atendimento


def _campos(dados) -> dict:
    return {
        "assunto": dados["assunto"],
        "descricao": dados["descricao"],
        "participantes": dados.get("participantes") or None,
        "data_hora": datetime.combine(dados["data"], dados["hora_inicio"]),
        "hora_termino": dados["hora_termino"],
        "modalidade": dados["modalidade"],
        "local": dados["local"],
    }


# --- Gestão: atendimento inicial (antes de existir o caso) ----------------------------

def registrar_atendimento_inicial(usuario, dados) -> Atendimento:
    """Assistido RN-02: a gestão registra o atendimento inicial; o caso é aberto depois."""
    assistido = db.session.get(Assistido, dados["assistido_id"])
    if assistido is None:
        raise NaoEncontrado("Assistido não encontrado.")
    if not assistido.usuario.ativo:
        raise DadosInvalidos("Este assistido está com o cadastro desativado.")

    atendimento = Atendimento(
        assistido_id=assistido.id, registrado_por_id=usuario.id, **_campos(dados)
    )
    db.session.add(atendimento)
    db.session.flush()
    # Sem caso ainda: o histórico fica com caso_id nulo e cita o atendimento.
    historico.registrar(
        None, usuario.id, "atendimento_inicial",
        f"Atendimento inicial #{atendimento.id} de {assistido.usuario.nome}: {dados['assunto']}",
    )
    db.session.commit()
    return atendimento


def listar_atendimentos_gestao(
    assistido_id=None, sem_caso=None, aluno_id=None, caso_id=None, situacao=None,
    de=None, ate=None, pagina=1, por_pagina=20,
):
    """Histórico geral da gestão. Devolve (paginação, resumo).

    aluno_id = estudante que registrou; situacao = situação do caso do atendimento;
    de/ate = data do atendimento (o dia 'ate' entra inteiro).
    """
    if situacao and situacao not in SITUACOES_CASO:
        raise DadosInvalidos(f"Situação inválida. Use uma destas: {', '.join(SITUACOES_CASO)}.")

    filtros = []
    if assistido_id is not None:
        filtros.append(Atendimento.assistido_id == assistido_id)
    if sem_caso is True:
        filtros.append(Atendimento.caso_id.is_(None))
    elif sem_caso is False:
        filtros.append(Atendimento.caso_id.is_not(None))
    if aluno_id is not None:
        filtros.append(Atendimento.aluno_id == aluno_id)
    if caso_id is not None:
        filtros.append(Atendimento.caso_id == caso_id)
    if situacao:
        filtros.append(Atendimento.caso.has(Caso.situacao == situacao))
    if de is not None:
        filtros.append(Atendimento.data_hora >= datetime.combine(de, time.min))
    if ate is not None:
        filtros.append(Atendimento.data_hora < datetime.combine(ate + timedelta(days=1), time.min))

    alunos_atuando = db.session.scalar(
        db.select(func.count(func.distinct(Atendimento.aluno_id))).where(*filtros)
    )

    consulta = db.select(Atendimento).where(*filtros).options(
        joinedload(Atendimento.registrado_por),
        joinedload(Atendimento.assistido).joinedload(Assistido.usuario),
        joinedload(Atendimento.caso),
    ).order_by(Atendimento.data_hora.desc(), Atendimento.id.desc())
    resultado = db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )
    return resultado, {"total": resultado.total, "alunos_atuando": alunos_atuando}