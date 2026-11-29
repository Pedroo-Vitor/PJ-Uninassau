from datetime import datetime, timedelta

from sqlalchemy.orm import joinedload

from ..extensions import db
from ..models.caso import Atendimento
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
    """Aluno vinculado registra um atendimento (RF-08). A visibilidade já garante o vínculo."""
    caso = obter_caso_visivel(usuario, caso_id)
    if caso.situacao == "encerrado":
        raise Conflito("Caso encerrado: não é possível registrar novos atendimentos.")

    atendimento = Atendimento(
        caso_id=caso.id,
        assistido_id=caso.assistido_id,
        aluno_id=usuario.aluno.id,
        registrado_por_id=usuario.id,
        assunto=dados["assunto"],
        descricao=dados["descricao"],
        participantes=dados.get("participantes") or None,
        data_hora=datetime.combine(dados["data"], dados["hora_inicio"]),
        hora_termino=dados["hora_termino"],
        modalidade=dados["modalidade"],
        local=dados["local"],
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