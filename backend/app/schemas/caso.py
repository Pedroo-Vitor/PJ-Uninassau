"""Entrada e saída (JSON) de casos e atendimentos."""
from datetime import date

from marshmallow import ValidationError, fields, validate, validates_schema

from ..models.caso import MODALIDADES_ATENDIMENTO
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