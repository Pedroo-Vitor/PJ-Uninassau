from datetime import date

from marshmallow import ValidationError, fields, validate, validates

from .comum import CPF, EMAIL, NOME, SENHA, BaseSchema, Telefone

# RN-04: o assistido só altera os dados de contato; o restante passa pela equipe.
CAMPOS_RESTRITOS_ASSISTIDO = frozenset({"nome", "email", "cpf", "ativo"})

UFS = (
    "AC", "AL", "AP", "AM", "BA", "CE", "DF", "ES", "GO", "MA", "MT", "MS", "MG", "PA",
    "PB", "PR", "PE", "PI", "RJ", "RN", "RS", "RO", "RR", "SC", "SP", "SE", "TO",
)
# Campos opcionais do cadastro completo (tela "Cadastrar assistido").
CAMPOS_COMPLEMENTARES = ("data_nascimento", "endereco", "cidade", "uf", "observacoes")


class _ComplementoSchema(BaseSchema):
    data_nascimento = fields.Date(
        allow_none=True, error_messages={"invalid": "Data inválida. Use AAAA-MM-DD."}
    )
    endereco = fields.String(
        allow_none=True, validate=validate.Length(max=200, error="Máximo de 200 caracteres.")
    )
    cidade = fields.String(
        allow_none=True, validate=validate.Length(max=80, error="Máximo de 80 caracteres.")
    )
    uf = fields.String(
        allow_none=True, validate=validate.OneOf(UFS, error="UF inválida.")
    )
    observacoes = fields.String(
        allow_none=True, validate=validate.Length(max=2000, error="Máximo de 2000 caracteres.")
    )

    @validates("data_nascimento")
    def _nascimento_no_passado(self, valor, **kwargs):
        if valor is not None and valor > date.today():
            raise ValidationError("A data de nascimento não pode estar no futuro.")


class AssistidoCriarSchema(_ComplementoSchema):
    nome = fields.String(required=True, validate=NOME)
    email = fields.Email(required=True, validate=EMAIL)
    cpf = CPF(required=True)
    telefone = Telefone(allow_none=True)
    senha = fields.String(validate=SENHA)


class AssistidoAtualizarSchema(_ComplementoSchema):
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
        "data_nascimento": (
            assistido.data_nascimento.isoformat() if assistido.data_nascimento else None
        ),
        "endereco": assistido.endereco,
        "cidade": assistido.cidade,
        "uf": assistido.uf,
        "observacoes": assistido.observacoes,
        "ativo": usuario.ativo,
        "primeiro_acesso": usuario.primeiro_acesso,
        "criado_em": usuario.criado_em.isoformat() if usuario.criado_em else None,
    }