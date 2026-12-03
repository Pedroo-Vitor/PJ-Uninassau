"""Entrada e saída (JSON) de atividades, prazos/eventos e orientações."""
from datetime import date

from marshmallow import ValidationError, fields, validate, validates_schema

from ..services.atividade_service import pode_desfazer_entrega, situacao_prazo
from .caso import OBRIGATORIO, _pessoa
from .comum import BaseSchema

RESULTADOS_VALIDACAO = ("validada", "revisao")
DATA_INVALIDA = "Data inválida. Use AAAA-MM-DD."


def _nao_no_passado(valor):
    if valor < date.today():
        raise ValidationError("O prazo não pode estar no passado.")


# --- Entrada ------------------------------------------------------------------

class AtividadeCriarSchema(BaseSchema):
    titulo = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=3, max=150, error="O título deve ter de 3 a 150 caracteres."),
    )
    descricao = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=5, max=5000, error="A descrição deve ter de 5 a 5000 caracteres."),
    )
    observacao = fields.String(
        allow_none=True, validate=validate.Length(max=1000, error="Máximo de 1000 caracteres.")
    )
    aluno_id = fields.Integer(required=True, error_messages=OBRIGATORIO)
    prazo = fields.Date(
        required=True,
        error_messages={**OBRIGATORIO, "invalid": DATA_INVALIDA},
        validate=_nao_no_passado,
    )


class EntregaSchema(BaseSchema):
    resposta = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=5, max=5000, error="A descrição do trabalho deve ter de 5 a 5000 caracteres."),
    )


class ValidacaoSchema(BaseSchema):
    resultado = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.OneOf(RESULTADOS_VALIDACAO, error="Resultado inválido. Use: {choices}."),
    )
    comentario = fields.String(
        allow_none=True, validate=validate.Length(max=5000, error="Máximo de 5000 caracteres.")
    )
    novo_prazo = fields.Date(
        allow_none=True, error_messages={"invalid": DATA_INVALIDA}, validate=_nao_no_passado
    )

    @validates_schema
    def _comentario_na_revisao(self, dados, **kwargs):
        if dados.get("resultado") == "revisao" and len((dados.get("comentario") or "").strip()) < 5:
            raise ValidationError(
                "Explique o que precisa ser revisado (mínimo de 5 caracteres).",
                field_name="comentario",
            )


class OrientacaoCriarSchema(BaseSchema):
    titulo = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=3, max=150, error="O título deve ter de 3 a 150 caracteres."),
    )
    texto = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=5, max=5000, error="A orientação deve ter de 5 a 5000 caracteres."),
    )
    # Vazio ou ausente = todos os alunos do caso.
    aluno_ids = fields.List(
        fields.Integer(), load_default=None, allow_none=True,
        error_messages={"invalid": "Envie uma lista de ids de alunos."},
    )


# --- Saída --------------------------------------------------------------------

def _iso(valor) -> str | None:
    return valor.isoformat() if valor else None


def _ref_caso(caso) -> dict:
    return {"id": caso.id, "titulo": caso.titulo, "assistido": _pessoa(caso.assistido)}


def atividade_para_dict(a) -> dict:
    return {
        "id": a.id,
        "caso_id": a.caso_id,
        "titulo": a.titulo,
        "descricao": a.descricao,
        "observacao": a.observacao,
        "status": a.status,
        "situacao_prazo": situacao_prazo(a),  # no_prazo | fora_do_prazo | entregue
        "prazo": _iso(a.prazo),
        "caso": _ref_caso(a.caso),
        "professor": _pessoa(a.professor),
        "aluno": _pessoa(a.aluno),
    }


def atividade_detalhe(a) -> dict:
    dados = atividade_para_dict(a)
    dados.update(
        resposta=a.resposta,
        criada_em=_iso(a.criada_em),
        entregue_em=_iso(a.entregue_em),
        validada_em=_iso(a.validada_em),
        pode_desfazer_entrega=pode_desfazer_entrega(a),
    )
    return dados


def orientacao_para_dict(o) -> dict:
    return {
        "id": o.id,
        "caso_id": o.caso_id,
        "titulo": o.titulo,
        "texto": o.texto,
        "criado_em": _iso(o.criado_em),
        "professor": _pessoa(o.professor),
        # Sem destinatário gravado = todos os alunos do caso.
        "destinatarios": [_pessoa(aluno) for aluno in (o.destinatarios or o.caso.alunos)],
        "para_todos": not o.destinatarios,
        "caso": _ref_caso(o.caso),
    }


def prazo_para_dict(p) -> dict:
    return {
        "id": p.id,
        "caso_id": p.caso_id,
        "atividade_id": p.atividade_id,
        "titulo": p.descricao,
        "data": _iso(p.data),
        "hora": p.hora.strftime("%H:%M") if p.hora else None,
        "local": p.local,
        "observacao": p.observacao,
        "concluido": p.concluido,
        "dias_restantes": (p.data - date.today()).days,  # negativo = já passou
        "caso": _ref_caso(p.caso),
    }