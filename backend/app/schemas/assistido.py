from marshmallow import fields

from .comum import CPF, EMAIL, NOME, SENHA, BaseSchema, Telefone

# RN-04: o assistido só altera os dados de contato; o restante passa pela equipe.
CAMPOS_RESTRITOS_ASSISTIDO = frozenset({"nome", "email", "cpf", "ativo"})


class AssistidoCriarSchema(BaseSchema):
    nome = fields.String(required=True, validate=NOME)
    email = fields.Email(required=True, validate=EMAIL)
    cpf = CPF(required=True)
    telefone = Telefone(allow_none=True)
    senha = fields.String(validate=SENHA)


class AssistidoAtualizarSchema(BaseSchema):
    """Edição feita pela gestão (PATCH: só os campos enviados são alterados)."""

    nome = fields.String(validate=NOME)
    email = fields.Email(validate=EMAIL)
    cpf = CPF()
    telefone = Telefone(allow_none=True)
    ativo = fields.Boolean()


class AssistidoContatoSchema(BaseSchema):
    """Edição feita pelo próprio assistido (RN-04): apenas o telefone."""

    telefone = Telefone(required=True, allow_none=True)


def assistido_para_dict(assistido) -> dict:
    usuario = assistido.usuario
    return {
        "id": assistido.id,
        "usuario_id": usuario.id,
        "nome": usuario.nome,
        "email": usuario.email,
        "cpf": assistido.cpf,
        "telefone": assistido.telefone,
        "ativo": usuario.ativo,
        "primeiro_acesso": usuario.primeiro_acesso,
        "criado_em": usuario.criado_em.isoformat() if usuario.criado_em else None,
    }