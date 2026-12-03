from sqlalchemy import String, func, or_
from sqlalchemy.orm import selectinload

from ..extensions import db
from ..models.usuario import PERFIL_ASSISTIDO, Assistido, Usuario
from ..schemas.assistido import CAMPOS_COMPLEMENTARES
from ..schemas.documentos import somente_digitos
from .erros import Conflito, DadosInvalidos, NaoEncontrado
from .usuario_service import email_em_uso, gerar_senha_temporaria, salvar_ou_conflito


def cpf_em_uso(cpf: str, ignorar_assistido_id: int | None = None) -> bool:
    consulta = db.select(Assistido.id).where(Assistido.cpf == cpf)
    if ignorar_assistido_id is not None:
        consulta = consulta.where(Assistido.id != ignorar_assistido_id)
    return db.session.scalar(consulta) is not None


def obter_assistido(assistido_id: int) -> Assistido:
    assistido = db.session.get(Assistido, assistido_id)
    if assistido is None:
        raise NaoEncontrado("Assistido não encontrado.")
    return assistido


def obter_assistido_do_usuario(usuario: Usuario) -> Assistido:
    if usuario.assistido is None:
        raise NaoEncontrado("Não há cadastro de assistido vinculado a este usuário.")
    return usuario.assistido


def criar_assistido(dados: dict) -> tuple[Assistido, str | None]:
    """RN-01: o cadastro inicial é feito pela equipe. Devolve (assistido, senha_temporaria)."""
    email = dados["email"].strip().lower()

    conflitos = {}
    if email_em_uso(email):
        conflitos["email"] = ["E-mail já cadastrado."]
    if cpf_em_uso(dados["cpf"]):
        conflitos["cpf"] = ["CPF já cadastrado."]
    if conflitos:
        raise Conflito("Já existe cadastro com estes dados.", conflitos)

    senha = dados.get("senha")
    senha_temporaria = None
    if not senha:
        senha = senha_temporaria = gerar_senha_temporaria()

    usuario = Usuario(
        nome=dados["nome"], email=email, perfil=PERFIL_ASSISTIDO, primeiro_acesso=True
    )
    usuario.set_senha(senha)
    assistido = Assistido(
        usuario=usuario,
        cpf=dados["cpf"],
        telefone=dados.get("telefone"),
        **{campo: dados.get(campo) for campo in CAMPOS_COMPLEMENTARES},
    )
    db.session.add(assistido)  # o usuário vai junto (cascade save-update)
    salvar_ou_conflito()
    return assistido, senha_temporaria


def listar_assistidos(q="", ativo=None, pagina=1, por_pagina=20):
    consulta = (
        db.select(Assistido)
        .join(Usuario, Assistido.usuario_id == Usuario.id)
        .options(selectinload(Assistido.usuario))
        .order_by(Usuario.nome, Assistido.id)
    )
    if ativo is not None:
        consulta = consulta.where(Usuario.ativo == ativo)
    if q:
        criterios = [
            Usuario.nome.icontains(q, autoescape=True),
            Usuario.email.icontains(q, autoescape=True),
            Assistido.cpf.contains(q, autoescape=True),
        ]
        digitos = somente_digitos(q)
        if len(digitos) >= 3:  # permite buscar o CPF digitado sem pontuação
            cpf_limpo = func.replace(
                func.replace(Assistido.cpf, ".", ""), "-", "", type_=String
            )
            criterios.append(cpf_limpo.like(f"%{digitos}%"))
        consulta = consulta.where(or_(*criterios))
    return db.paginate(
        consulta, page=pagina, per_page=por_pagina, max_per_page=100, error_out=False
    )


def atualizar_assistido(assistido: Assistido, dados: dict) -> Assistido:
    """Edição feita pela gestão (todos os campos)."""
    if not dados:
        raise DadosInvalidos("Informe ao menos um campo para atualizar.")
    usuario = assistido.usuario

    conflitos = {}
    if "email" in dados and email_em_uso(dados["email"].strip().lower(), usuario.id):
        conflitos["email"] = ["E-mail já cadastrado."]
    if "cpf" in dados and cpf_em_uso(dados["cpf"], assistido.id):
        conflitos["cpf"] = ["CPF já cadastrado."]
    if conflitos:
        raise Conflito("Já existe cadastro com estes dados.", conflitos)

    if "nome" in dados:
        usuario.nome = dados["nome"]
    if "email" in dados:
        usuario.email = dados["email"]  # o model normaliza (strip + minúsculas)
    if "ativo" in dados:
        usuario.ativo = dados["ativo"]
    if "cpf" in dados:
        assistido.cpf = dados["cpf"]
    if "telefone" in dados:
        assistido.telefone = dados["telefone"]
        for campo in CAMPOS_COMPLEMENTARES:
            if campo in dados:
                setattr(assistido, campo, dados[campo])
    salvar_ou_conflito()
    return assistido


def atualizar_contato(assistido: Assistido, dados: dict) -> Assistido:
    """RN-04: o próprio assistido só altera o telefone."""
    assistido.telefone = dados["telefone"]
    salvar_ou_conflito()
    return assistido


def desativar_assistido(assistido: Assistido) -> Assistido:
    """Exclusão lógica: preserva atendimentos e casos já ligados a ele (integridade)."""
    assistido.usuario.ativo = False
    salvar_ou_conflito()
    return assistido