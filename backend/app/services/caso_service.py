from datetime import date

from sqlalchemy import func, or_
from sqlalchemy.orm import joinedload, selectinload

from ..extensions import db
from ..models.caso import SITUACOES_CASO, Atendimento, Caso, Historico
from ..models.usuario import PERFIL_GESTAO, Aluno, Assistido, Professor, Usuario
from . import historico
from .erros import Conflito, DadosInvalidos, NaoEncontrado, Proibido
from .usuario_service import salvar_ou_conflito
from .visibilidade import filtro_casos_visiveis, obter_caso_visivel

ROTULO_SITUACAO = {"em_andamento": "Em andamento", "pendente": "Pendente", "encerrado": "Encerrado"}


def listar_casos(
    usuario, situacao=None, q="", assistido_id=None, aluno_id=None,
    professor_id=None, de=None, ate=None, pagina=1, por_pagina=20,
):
    """Devolve (paginação, contagens). As contagens ignoram o filtro de situação,
    para os chips "Todos (3) / Em andamento (1)..." continuarem fixos, mas
    respeitam os demais filtros (busca, pessoas e período de abertura)."""
    if situacao and situacao not in SITUACOES_CASO:
        raise DadosInvalidos(f"Situação inválida. Use uma destas: {', '.join(SITUACOES_CASO)}.")

    filtros = [filtro_casos_visiveis(usuario)]
    if assistido_id is not None:
        filtros.append(Caso.assistido_id == assistido_id)
    if aluno_id is not None:
        filtros.append(Caso.alunos.any(Aluno.id == aluno_id))
    if professor_id is not None:
        filtros.append(Caso.professor_id == professor_id)
    if de is not None:
        filtros.append(Caso.data_abertura >= de)
    if ate is not None:
        filtros.append(Caso.data_abertura <= ate)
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

# --- Abertura, vínculos e situação (RN-02 do assistido, RN-03, RN-05) ----------------

def _exigir_aberto(caso, acao: str) -> None:
    if caso.situacao == "encerrado":
        raise Conflito(f"Caso encerrado: não é possível {acao}.")


def abrir_caso(usuario, dados) -> Caso:
    """A gestão abre o caso a partir do atendimento inicial. Nasce em andamento."""
    atendimento = db.session.get(Atendimento, dados["atendimento_id"])
    if atendimento is None:
        raise NaoEncontrado("Atendimento não encontrado.")
    if atendimento.caso_originado is not None or atendimento.caso_id is not None:
        raise Conflito("Este atendimento já está ligado a um caso.")

    numero = dados.get("numero_processo") or None
    if numero and db.session.scalar(db.select(Caso.id).where(Caso.numero_processo == numero)):
        raise Conflito(
            "Já existe um caso com este número de processo.",
            {"numero_processo": ["Número de processo já cadastrado."]},
        )

    caso = Caso(
        atendimento_id=atendimento.id,
        assistido_id=atendimento.assistido_id,
        numero_processo=numero,
        titulo=dados["titulo"],
        area=dados["area"],
        descricao=dados.get("descricao") or None,
        forum_vara=dados.get("forum_vara") or None,
        situacao="em_andamento",
        data_abertura=date.today(),
    )
    db.session.add(caso)
    db.session.flush()
    atendimento.caso_id = caso.id  # o atendimento de origem passa a aparecer no caso
    historico.registrar(
        caso.id, usuario.id, "caso_aberto",
        f"Caso aberto a partir do atendimento: {atendimento.assunto or atendimento.id}",
    )
    salvar_ou_conflito("Já existe um caso com este número de processo.")
    return caso


def vincular_aluno(usuario, caso_id, dados) -> Caso:
    caso = obter_caso_visivel(usuario, caso_id)
    _exigir_aberto(caso, "vincular alunos")
    aluno = db.session.get(Aluno, dados["aluno_id"])
    if aluno is None:
        raise NaoEncontrado("Aluno não encontrado.")
    if not aluno.usuario.ativo:
        raise DadosInvalidos("Este aluno está com o acesso desativado.")
    if aluno in caso.alunos:
        raise Conflito("Este aluno já está vinculado ao caso.")

    caso.alunos.append(aluno)
    historico.registrar(caso.id, usuario.id, "aluno_vinculado", f"Aluno vinculado: {aluno.usuario.nome}")
    salvar_ou_conflito("Este aluno já está vinculado ao caso.")
    return caso

def desvincular_aluno(usuario, caso_id, aluno_id) -> Caso:
    """Remove o aluno da equipe. O caso não pode ficar sem nenhum aluno responsável."""
    caso = obter_caso_visivel(usuario, caso_id)
    _exigir_aberto(caso, "desvincular alunos")
    aluno = next((a for a in caso.alunos if a.id == aluno_id), None)
    if aluno is None:
        raise NaoEncontrado("Este aluno não está vinculado ao caso.")
    if len(caso.alunos) == 1:
        raise Conflito(
            "O caso precisa de pelo menos um aluno responsável. "
            "Vincule outro aluno antes de remover este."
        )

    caso.alunos.remove(aluno)
    historico.registrar(
        caso.id, usuario.id, "aluno_desvinculado", f"Aluno desvinculado: {aluno.usuario.nome}"
    )
    db.session.commit()
    return caso

def definir_professor(usuario, caso_id, dados) -> Caso:
    caso = obter_caso_visivel(usuario, caso_id)
    _exigir_aberto(caso, "alterar o professor")
    professor = db.session.get(Professor, dados["professor_id"])
    if professor is None:
        raise NaoEncontrado("Professor não encontrado.")
    if not professor.usuario.ativo:
        raise DadosInvalidos("Este professor está com o acesso desativado.")
    if caso.professor_id == professor.id:
        raise Conflito("Este professor já supervisiona o caso.")

    anterior = caso.professor.usuario.nome if caso.professor else None
    caso.professor = professor
    if anterior:
        descricao = f"Professor alterado: {anterior} -> {professor.usuario.nome}"
    else:
        descricao = f"Professor definido: {professor.usuario.nome}"
    historico.registrar(caso.id, usuario.id, "professor_definido", descricao)
    db.session.commit()
    return caso


def alterar_situacao(usuario, caso_id, dados) -> Caso:
    """Professor (do caso) e gestão alteram; o aluno nem chega aqui (403 na rota).

    Decisões (RN-04 do professor): reabrir caso encerrado e informar uma data de
    encerramento diferente de hoje são ações só da gestão.
    """
    caso = obter_caso_visivel(usuario, caso_id)  # professor: só os supervisionados
    nova = dados["situacao"]
    data_encerramento = dados.get("data_encerramento")
    gestao = usuario.perfil == PERFIL_GESTAO

    if nova == caso.situacao:
        raise Conflito("O caso já está nesta situação.")
    if caso.situacao == "encerrado" and not gestao:
        raise Proibido("Só a gestão pode reabrir um caso encerrado.")
    if data_encerramento is not None and not gestao:
        raise Proibido("Só a gestão pode informar a data de encerramento.")
    if data_encerramento is not None and data_encerramento < caso.data_abertura:
        raise DadosInvalidos(
            "Dados inválidos.",
            {"data_encerramento": ["A data de encerramento não pode ser anterior à abertura."]},
        )

    anterior = caso.situacao
    caso.situacao = nova
    caso.data_encerramento = (data_encerramento or date.today()) if nova == "encerrado" else None
    historico.registrar(
        caso.id, usuario.id, "situacao_alterada",
        f"{ROTULO_SITUACAO[anterior]} -> {ROTULO_SITUACAO[nova]}. Motivo: {dados['justificativa']}",
    )
    db.session.commit()
    return caso


def listar_historico(usuario, caso_id) -> list[Historico]:
    caso = obter_caso_visivel(usuario, caso_id)
    return db.session.scalars(
        db.select(Historico)
        .where(Historico.caso_id == caso.id)
        .options(joinedload(Historico.usuario))
        .order_by(Historico.criado_em.desc(), Historico.id.desc())
    ).all()