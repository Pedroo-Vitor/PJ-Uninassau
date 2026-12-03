"""Painel da gestão (GET /api/dashboard). Os números saem do banco com COUNT ... GROUP BY."""
from datetime import date, datetime, time, timedelta

from sqlalchemy import extract, func

from ..extensions import db
from ..models.caso import SITUACOES_CASO, Atendimento, Atividade, Caso, Prazo, caso_aluno
from ..models.usuario import Aluno, Professor, Usuario
from .erros import DadosInvalidos

DIAS_PRAZOS_PROXIMOS = 7
MESES_NO_GRAFICO = 6
# Atividades em que o aluno ainda precisa agir (a fazer ou devolvida para revisão).
STATUS_PENDENTES = ("pendente", "revisao")


def _primeiro_dia(referencia: date, meses_atras: int) -> date:
    """Primeiro dia do mês que fica 'meses_atras' meses antes de 'referencia'."""
    indice = referencia.year * 12 + (referencia.month - 1) - meses_atras
    return date(indice // 12, indice % 12 + 1, 1)


def _atendimentos_por_mes(hoje: date) -> list[dict]:
    """Últimos MESES_NO_GRAFICO meses, inclusive os meses sem atendimento (total 0)."""
    desde = _primeiro_dia(hoje, MESES_NO_GRAFICO - 1)
    ano = extract("year", Atendimento.data_hora)
    mes = extract("month", Atendimento.data_hora)
    linhas = db.session.execute(
        db.select(ano, mes, func.count(Atendimento.id))
        .where(Atendimento.data_hora >= datetime.combine(desde, time.min))
        .group_by(ano, mes)
    ).all()
    totais = {(int(a), int(m)): n for a, m, n in linhas}
    meses = [_primeiro_dia(hoje, i) for i in range(MESES_NO_GRAFICO - 1, -1, -1)]
    return [
        {"mes": f"{d.year}-{d.month:02d}", "total": totais.get((d.year, d.month), 0)}
        for d in meses
    ]


def _casos_por_professor() -> list[dict]:
    total = func.count(Caso.id)
    linhas = db.session.execute(
        db.select(Professor.id, Usuario.nome, total)
        .join(Usuario, Professor.usuario_id == Usuario.id)
        .join(Caso, Caso.professor_id == Professor.id)
        .group_by(Professor.id, Usuario.nome)
        .order_by(total.desc(), Usuario.nome)
    ).all()
    return [{"id": i, "nome": nome, "total": n} for i, nome, n in linhas]


def _casos_por_aluno() -> list[dict]:
    total = func.count(caso_aluno.c.caso_id)
    linhas = db.session.execute(
        db.select(Aluno.id, Usuario.nome, total)
        .select_from(caso_aluno)
        .join(Aluno, Aluno.id == caso_aluno.c.aluno_id)
        .join(Usuario, Aluno.usuario_id == Usuario.id)
        .group_by(Aluno.id, Usuario.nome)
        .order_by(total.desc(), Usuario.nome)
    ).all()
    return [{"id": i, "nome": nome, "total": n} for i, nome, n in linhas]


def dashboard(de: date | None = None, ate: date | None = None) -> dict:
    """Sem período informado: do dia 1º do mês atual até hoje."""
    hoje = date.today()
    de = de or hoje.replace(day=1)
    ate = ate or hoje
    if de > ate:
        raise DadosInvalidos(
            "Dados inválidos.", {"de": ["A data inicial não pode ser depois da data final."]}
        )
    # data_hora é DateTime: o período vai de 00:00 de 'de' até 23:59:59 de 'ate'.
    inicio = datetime.combine(de, time.min)
    fim = datetime.combine(ate + timedelta(days=1), time.min)

    atendimentos_periodo = db.session.scalar(
        db.select(func.count(Atendimento.id)).where(
            Atendimento.data_hora >= inicio, Atendimento.data_hora < fim
        )
    )
    novos_casos = db.session.scalar(
        db.select(func.count(Caso.id)).where(Caso.data_abertura.between(de, ate))
    )
    por_situacao = dict(
        db.session.execute(
            db.select(Caso.situacao, func.count(Caso.id)).group_by(Caso.situacao)
        ).all()
    )
    situacoes = {s: por_situacao.get(s, 0) for s in SITUACOES_CASO}

    # Atividades e prazos de casos encerrados não contam: não há mais o que fazer neles.
    atividades_pendentes = db.session.scalar(
        db.select(func.count(Atividade.id))
        .select_from(Atividade)
        .join(Caso, Atividade.caso_id == Caso.id)
        .where(Atividade.status.in_(STATUS_PENDENTES), Caso.situacao != "encerrado")
    )
    prazos_proximos = db.session.scalar(
        db.select(func.count(Prazo.id))
        .select_from(Prazo)
        .join(Caso, Prazo.caso_id == Caso.id)
        .where(
            Prazo.concluido.is_(False),
            Prazo.data.between(hoje, hoje + timedelta(days=DIAS_PRAZOS_PROXIMOS)),
            Caso.situacao != "encerrado",
        )
    )

    return {
        "periodo": {"de": de.isoformat(), "ate": ate.isoformat()},
        "atendimentos": {
            "no_periodo": atendimentos_periodo,
            "por_mes": _atendimentos_por_mes(hoje),
        },
        "casos": {
            "novos_no_periodo": novos_casos,
            "ativos": situacoes["em_andamento"],
            "encerrados": situacoes["encerrado"],
            "todos": sum(situacoes.values()),
            "por_situacao": situacoes,
        },
        "atividades_pendentes": atividades_pendentes,
        "prazos_proximos": prazos_proximos,
        "casos_por_professor": _casos_por_professor(),
        "casos_por_aluno": _casos_por_aluno(),
    }