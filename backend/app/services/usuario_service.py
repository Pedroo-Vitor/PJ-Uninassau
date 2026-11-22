import secrets

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload

from ..extensions import db
from ..models.usuario import (
    PERFIL_ALUNO,
    PERFIL_ASSISTIDO,
    PERFIL_PROFESSOR,
    PERFIS,
    Aluno,
    Professor,
    Usuario,
)
from .erros import Conflito, DadosInvalidos, NaoEncontrado, Proibido


def gerar_senha_temporaria() -> str:
    return secrets.token_urlsafe(9)  # 12 caracteres


def salvar_ou_conflito(mensagem: str = "Já existe um cadastro com estes dados.") -> None:
    """Commit com proteção contra corrida: se o banco recusar por unicidade, vira 409."""
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        raise Conflito(mensagem) from None


def email_em_uso(email: str, ignorar_usuario_id: int | None = None) -> bool:
    consulta = db.select(Usuario.id).where(Usuario.email == email)
    if ignorar_usuario_id is not None:
        consulta = consulta.where(Usuario.id != ignorar_usuario_id)
    return db.session.scalar(consulta) is not None


def matricula_em_uso(perfil: str, matricula: str, ignorar_id: int | None = None) -> bool:
    modelo = Aluno if perfil == PERFIL_ALUNO else Professor
    consulta = db.select(modelo.id).where(modelo.matricula == matricula)
    if ignorar_id is not None:
        consulta = consulta.where(modelo.id != ignorar_id)
    return db.session.scalar(consulta) is not None


def obter_usuario(usuario_id: int) -> Usuario:
    usuario = db.session.get(Usuario, usuario_id)
    if usuario is None:
        raise NaoEncontrado("Usuário não encontrado.")
    return usuario


def criar_usuario(dados: dict) -> tuple[Usuario, str | None]:
    """Cria aluno, professor ou gestão (RN-01: cadastro feito pela equipe de gestão).

    Devolve (usuario, senha_temporaria). A senha só é devolvida se foi gerada aqui.
    """
    perfil = dados["perfil"]
    email = dados["email"].strip().lower()

    conflitos = {}
    if email_em_uso(email):
        conflitos["email"] = ["E-mail já cadastrado."]
    if perfil in (PERFIL_ALUNO, PERFIL_PROFESSOR) and matricula_em_uso(perfil, dados["matricula"]):
        conflitos["matricula"] = ["Matrícula já cadastrada."]
    if conflitos:
        raise Conflito("Já existe cadastro com estes dados.", conflitos)

    senha = dados.get("senha")
    senha_temporaria = None
    if not senha:
        senha = senha_temporaria = gerar_senha_temporaria()

    usuario = Usuario(nome=dados["nome"], email=email, perfil=perfil, primeiro_acesso=True)
    usuario.set_senha(senha)
    if perfil == PERFIL_ALUNO:
        usuario.aluno = Aluno(matricula=dados["matricula"], periodo=dados.get("periodo"))
    elif perfil == PERFIL_PROFESSOR:
        usuario.professor = Professor(matricula=dados["matricula"])
    db.session.add(usuario)
    salvar_ou_conflito()
    return usuario, senha_temporaria


def listar_usuarios(perfil=None, ativo=None, q="", pagina=1, por_pagina=20):
    if perfil and perfil not in PERFIS:
        raise DadosInvalidos(f"Perfil inválido. Use um destes: {', '.join(PERFIS)}.")
    consulta = (
        db.select(Usuario)
        .options(
            selectinload(Usuario.aluno),
            selectinload(Usuario.professor),
            selectinload(Usuario.assistido),
        )
        .order_by(Usuario.nome, Usuario.id)
    )
    if perfil:
        consulta = consulta.where(Usuario.perfil == perfil)
    if ativo is not None:
        consulta = consulta.where(Usuario.ativo == ativo)
    if q:
        consulta = consulta.where(
            or_(
                Usuario.nome.icontains(q, autoescape=True),
                Usuario.email.icontains(q, autoescape=True),
            )
        )
    return db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )


def atualizar_usuario(usuario: Usuario, dados: dict, solicitante: Usuario) -> Usuario:
    if not dados:
        raise DadosInvalidos("Informe ao menos um campo para atualizar.")
    perfil = usuario.perfil
    if perfil == PERFIL_ASSISTIDO:
        raise DadosInvalidos("Assistidos são gerenciados em /api/assistidos.")
    if dados.get("ativo") is False and usuario.id == solicitante.id:
        raise Proibido("Você não pode desativar a própria conta.")
    if "matricula" in dados and perfil not in (PERFIL_ALUNO, PERFIL_PROFESSOR):
        raise DadosInvalidos("Este perfil não possui matrícula.")
    if "periodo" in dados and perfil != PERFIL_ALUNO:
        raise DadosInvalidos("O período só se aplica a alunos.")

    linha = usuario.aluno or usuario.professor
    if ("matricula" in dados or "periodo" in dados) and linha is None:
        raise DadosInvalidos("Este usuário não tem registro de matrícula para ser alterado.")

    conflitos = {}
    if "email" in dados and email_em_uso(dados["email"].strip().lower(), usuario.id):
        conflitos["email"] = ["E-mail já cadastrado."]
    if "matricula" in dados and matricula_em_uso(perfil, dados["matricula"], linha.id):
        conflitos["matricula"] = ["Matrícula já cadastrada."]
    if conflitos:
        raise Conflito("Já existe cadastro com estes dados.", conflitos)

    if "nome" in dados:
        usuario.nome = dados["nome"]
    if "email" in dados:
        usuario.email = dados["email"]  # o model normaliza (strip + minúsculas)
    if "ativo" in dados:
        usuario.ativo = dados["ativo"]
    if "matricula" in dados:
        linha.matricula = dados["matricula"]
    if "periodo" in dados:
        linha.periodo = dados["periodo"]
    salvar_ou_conflito()
    return usuario