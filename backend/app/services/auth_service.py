from flask_jwt_extended import create_access_token
from sqlalchemy import String, func
from werkzeug.security import check_password_hash, generate_password_hash

from ..extensions import db
from ..models.usuario import Aluno, Assistido, Professor, Usuario
from ..schemas.documentos import somente_digitos


class CredenciaisInvalidas(Exception):
    pass


class ContaInativa(Exception):
    pass


class PerfilIncorreto(Exception):
    pass


# Evita revelar por tempo de resposta quais identificadores existem.
_HASH_FALSO = generate_password_hash("senha-descartavel")


def buscar_usuario(identificador: str) -> Usuario | None:
    """Acha o usuário por e-mail, matrícula (aluno/professor) ou CPF (assistido)."""
    texto = (identificador or "").strip()
    if not texto:
        return None

    if "@" in texto:  # e-mail (a Gestão não tem matrícula nem CPF)
        return db.session.scalar(db.select(Usuario).filter_by(email=texto.lower()))

    for modelo in (Aluno, Professor):  # matrícula
        linha = db.session.scalar(db.select(modelo).filter_by(matricula=texto))
        if linha is not None:
            return linha.usuario

    digitos = somente_digitos(texto)  # CPF: compara só os dígitos
    if len(digitos) == 11:
        cpf_limpo = func.replace(
            func.replace(Assistido.cpf, ".", ""), "-", "", type_=String
        )
        assistido = db.session.scalar(db.select(Assistido).where(cpf_limpo == digitos))
        if assistido is not None:
            return assistido.usuario
    return None


def autenticar(identificador: str, senha: str, perfil: str | None = None) -> Usuario:
    usuario = buscar_usuario(identificador)
    if usuario is None:
        check_password_hash(_HASH_FALSO, senha or "")
        raise CredenciaisInvalidas()
    if not usuario.check_senha(senha or ""):
        raise CredenciaisInvalidas()
    if not usuario.ativo:
        raise ContaInativa()
    # Só depois da senha, para não revelar o perfil de quem não provou ser o dono.
    if perfil is not None and usuario.perfil != perfil:
        raise PerfilIncorreto()
    return usuario


def gerar_token(usuario: Usuario) -> str:
    return create_access_token(
        identity=str(usuario.id), additional_claims={"perfil": usuario.perfil}
    )