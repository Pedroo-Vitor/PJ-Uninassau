"""Entrada e saída (JSON) de casos e atendimentos."""
from datetime import date

from marshmallow import ValidationError, fields, validate, validates_schema

from ..models.caso import MODALIDADES_ATENDIMENTO, SITUACOES_CASO
from ..models.usuario import PERFIL_GESTAO
from .comum import BaseSchema

NOME_EQUIPE = "Equipe NPJ"
OBRIGATORIO = {"required": "Campo obrigatório.", "null": "Campo obrigatório."}


# --- Saída: casos ---------------------------------------------------------------

def _pessoa(linha, com_telefone=False) -> dict | None:
    """Aluno, professor ou assistido: precisa de .id, .usuario.nome e (opcional) .telefone."""
    if linha is None:
        return None
    dados = {"id": linha.id, "nome": linha.usuario.nome}
    if com_telefone:
        dados["telefone"] = getattr(linha, "telefone", None)
    return dados


def caso_resumo(caso) -> dict:
    return {
        "id": caso.id,
        "numero_processo": caso.numero_processo,
        "titulo": caso.titulo,
        "area": caso.area,
        "situacao": caso.situacao,
        "data_abertura": caso.data_abertura.isoformat() if caso.data_abertura else None,
        "assistido": _pessoa(caso.assistido),
        "professor": _pessoa(caso.professor),
        "alunos": [_pessoa(a) for a in caso.alunos],
    }


def caso_detalhe(caso) -> dict:
    dados = caso_resumo(caso)
    dados.update(
        descricao=caso.descricao,
        forum_vara=caso.forum_vara,
        data_encerramento=caso.data_encerramento.isoformat() if caso.data_encerramento else None,
        assistido=_pessoa(caso.assistido, com_telefone=True),
        professor=_pessoa(caso.professor, com_telefone=True),
        alunos=[_pessoa(a, com_telefone=True) for a in caso.alunos],
    )
    return dados


# --- Saída: atendimentos --------------------------------------------------------

def _hora(valor) -> str | None:
    return valor.strftime("%H:%M") if valor else None


def atendimento_para_dict(a) -> dict:
    quem = a.registrado_por
    if quem is None:
        registrado_por = None
    elif quem.perfil == PERFIL_GESTAO:
        registrado_por = NOME_EQUIPE  # a triagem aparece como "Equipe NPJ"
    else:
        registrado_por = quem.nome
    return {
        "id": a.id,
        "caso_id": a.caso_id,
        "assunto": a.assunto,
        "descricao": a.descricao,
        "participantes": a.participantes,
        "data": a.data_hora.date().isoformat(),
        "hora_inicio": _hora(a.data_hora),
        "hora_termino": _hora(a.hora_termino),
        "modalidade": a.modalidade,
        "local": a.local,
        "registrado_por": registrado_por,
    }

def atendimento_com_assistido(a) -> dict:
    """Atendimento visto pela gestão (inclusive o inicial, ainda sem caso)."""
    dados = atendimento_para_dict(a)
    dados["assistido"] = _pessoa(a.assistido)
    dados["caso_originado_id"] = a.caso_originado.id if a.caso_originado else None
    dados["caso"] = {"id": a.caso.id, "titulo": a.caso.titulo} if a.caso else None
    return dados

def atendimento_detalhe(a) -> dict:
    dados = atendimento_para_dict(a)
    dados["caso"] = {
        "id": a.caso.id,
        "titulo": a.caso.titulo,
        "assistido": _pessoa(a.caso.assistido),
    }
    return dados


# --- Entrada: atendimentos ------------------------------------------------------

class AtendimentoCriarSchema(BaseSchema):
    assunto = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=3, max=150, error="O assunto deve ter de 3 a 150 caracteres."),
    )
    descricao = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=5, max=5000, error="A descrição deve ter de 5 a 5000 caracteres."),
    )
    participantes = fields.String(
        allow_none=True, validate=validate.Length(max=1000, error="Máximo de 1000 caracteres.")
    )
    data = fields.Date(
        required=True,
        error_messages={**OBRIGATORIO, "invalid": "Data inválida. Use AAAA-MM-DD."},
    )
    hora_inicio = fields.Time(
        required=True, format="%H:%M",
        error_messages={**OBRIGATORIO, "invalid": "Horário inválido. Use HH:MM."},
    )
    hora_termino = fields.Time(
        required=True, format="%H:%M",
        error_messages={**OBRIGATORIO, "invalid": "Horário inválido. Use HH:MM."},
    )
    modalidade = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.OneOf(
            MODALIDADES_ATENDIMENTO, error="Modalidade inválida. Use: {choices}."
        ),
    )
    local = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=2, max=150, error="O local deve ter de 2 a 150 caracteres."),
    )

    @validates_schema
    def _datas_e_horarios(self, dados, **kwargs):
        inicio, termino = dados.get("hora_inicio"), dados.get("hora_termino")
        if inicio and termino and termino <= inicio:
            raise ValidationError("O término deve ser depois do início.", field_name="hora_termino")
        if dados.get("data") and dados["data"] > date.today():
            raise ValidationError("A data não pode estar no futuro.", field_name="data")

class AtendimentoInicialSchema(AtendimentoCriarSchema):
    """Atendimento inicial da gestão: igual ao do aluno, mais o assistido."""

    assistido_id = fields.Integer(required=True, error_messages=OBRIGATORIO)


# --- Entrada: abertura de caso, vínculos e situação --------------------------------

class CasoAbrirSchema(BaseSchema):
    atendimento_id = fields.Integer(required=True, error_messages=OBRIGATORIO)
    titulo = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=3, max=150, error="O nome do caso deve ter de 3 a 150 caracteres."),
    )
    area = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(min=3, max=60, error="A área deve ter de 3 a 60 caracteres."),
    )
    descricao = fields.String(
        allow_none=True, validate=validate.Length(max=5000, error="Máximo de 5000 caracteres.")
    )
    forum_vara = fields.String(
        allow_none=True, validate=validate.Length(max=150, error="Máximo de 150 caracteres.")
    )
    numero_processo = fields.String(
        allow_none=True, validate=validate.Length(max=30, error="Máximo de 30 caracteres.")
    )


class VincularAlunoSchema(BaseSchema):
    aluno_id = fields.Integer(required=True, error_messages=OBRIGATORIO)


class DefinirProfessorSchema(BaseSchema):
    professor_id = fields.Integer(required=True, error_messages=OBRIGATORIO)


# A justificativa vai para o histórico, que guarda até 255 caracteres com o prefixo.
TAM_JUSTIFICATIVA = 200


class SituacaoSchema(BaseSchema):
    situacao = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.OneOf(SITUACOES_CASO, error="Situação inválida. Use: {choices}."),
    )
    justificativa = fields.String(
        required=True, error_messages=OBRIGATORIO,
        validate=validate.Length(
            min=5, max=TAM_JUSTIFICATIVA,
            error=f"A justificativa deve ter de 5 a {TAM_JUSTIFICATIVA} caracteres.",
        ),
    )
    # Só a gestão informa; sem ela, o encerramento usa a data de hoje.
    data_encerramento = fields.Date(
        allow_none=True, error_messages={"invalid": "Data inválida. Use AAAA-MM-DD."}
    )

    @validates_schema
    def _data_encerramento(self, dados, **kwargs):
        data = dados.get("data_encerramento")
        if data is None:
            return
        if dados.get("situacao") != "encerrado":
            raise ValidationError(
                "Informe a data só ao encerrar o caso.", field_name="data_encerramento"
            )
        if data > date.today():
            raise ValidationError(
                "A data de encerramento não pode estar no futuro.", field_name="data_encerramento"
            )


# --- Saída: histórico -------------------------------------------------------------

def historico_para_dict(h) -> dict:
    return {
        "id": h.id,
        "acao": h.acao,
        "descricao": h.descricao,
        "criado_em": h.criado_em.isoformat() if h.criado_em else None,
        "usuario": h.usuario.nome if h.usuario else None,
    }