from marshmallow import ValidationError, fields, validate, validates_schema

from ..models.usuario import PERFIL_ALUNO, PERFIL_GESTAO, PERFIL_PROFESSOR
from .comum import EMAIL, NOME, SENHA, BaseSchema

# Assistidos têm cadastro próprio em /api/assistidos.
PERFIS_DE_EQUIPE = (PERFIL_ALUNO, PERFIL_PROFESSOR, PERFIL_GESTAO)

MATRICULA = validate.Length(min=1, max=20, error="A matrícula deve ter de 1 a 20 caracteres.")
PERIODO = validate.Range(min=1, max=12, error="O período deve estar entre 1 e 12.")


class UsuarioCriarSchema(BaseSchema):
    nome = fields.String(required=True, validate=NOME)
    email = fields.Email(required=True, validate=EMAIL)
    perfil = fields.String(
        required=True,
        validate=validate.OneOf(
            PERFIS_DE_EQUIPE,
            error="Perfil inválido. Use um destes: {choices}. "
            "Assistidos são cadastrados em /api/assistidos.",
        ),
    )
    senha = fields.String(validate=SENHA)
    matricula = fields.String(validate=MATRICULA)
    periodo = fields.Integer(allow_none=True, validate=PERIODO)

    @validates_schema
    def _regras_por_perfil(self, dados, **kwargs):
        perfil = dados.get("perfil")
        if perfil in (PERFIL_ALUNO, PERFIL_PROFESSOR) and not dados.get("matricula"):
            raise ValidationError("A matrícula é obrigatória para este perfil.", field_name="matricula")
        if perfil == PERFIL_GESTAO and dados.get("matricula"):
            raise ValidationError("O perfil gestão não possui matrícula.", field_name="matricula")
        if perfil != PERFIL_ALUNO and dados.get("periodo") is not None:
            raise ValidationError("O período só se aplica a alunos.", field_name="periodo")


class UsuarioAtualizarSchema(BaseSchema):
    """PATCH: só os campos enviados são alterados. O perfil não muda."""

    nome = fields.String(validate=NOME)
    email = fields.Email(validate=EMAIL)
    ativo = fields.Boolean()
    matricula = fields.String(validate=MATRICULA)
    periodo = fields.Integer(allow_none=True, validate=PERIODO)

def _mascarar_cpf(cpf):
    """000.000.000-00 -> 000.***.***-00 (minimização de dados, LGPD)."""
    if not cpf or len(cpf) != 14:
        return None
    return f"{cpf[:3]}.***.***-{cpf[-2:]}"

def usuario_para_dict(usuario) -> dict:
    dados = usuario.to_dict()
    linha = usuario.aluno or usuario.professor or usuario.assistido  # no máximo uma existe
    dados.update(
        ativo=usuario.ativo,
        criado_em=usuario.criado_em.isoformat() if usuario.criado_em else None,
        perfil_id=linha.id if linha else None,  # id em aluno/professor/assistido (usado nos vínculos)
        matricula=getattr(linha, "matricula", None),
        periodo=getattr(linha, "periodo", None),
        cpf_mascarado=_mascarar_cpf(getattr(linha, "cpf", None)),
    )
    return dados