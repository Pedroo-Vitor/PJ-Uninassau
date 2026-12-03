"""Atendimento inicial da gestão (Assistido RN-02). Os atendimentos de um caso
ficam em /casos/<id>/atendimentos (routes/casos.py)."""
from flask import Blueprint, g, jsonify, request

from ..auth import role_required
from ..schemas.caso import AtendimentoInicialSchema, atendimento_com_assistido
from ..services import atendimento_service as svc
from .utils import corpo_json, filtro_bool, filtro_periodo, pagina_para_dict, paginacao

bp = Blueprint("atendimentos", __name__)


@bp.post("/atendimentos")
@role_required("gestao")
def registrar_inicial():
    dados = AtendimentoInicialSchema().load(corpo_json())
    atendimento = svc.registrar_atendimento_inicial(g.usuario_atual, dados)
    return jsonify(atendimento=atendimento_com_assistido(atendimento)), 201


@bp.get("/atendimentos")
@role_required("gestao")
def listar():
    pagina, por_pagina = paginacao()
    de, ate = filtro_periodo()
    resultado, resumo = svc.listar_atendimentos_gestao(
        assistido_id=request.args.get("assistido_id", type=int),
        sem_caso=filtro_bool("sem_caso"),
        aluno_id=request.args.get("aluno_id", type=int),
        caso_id=request.args.get("caso_id", type=int),
        situacao=request.args.get("situacao") or None,
        de=de,
        ate=ate,
        pagina=pagina,
        por_pagina=por_pagina,
    )
    corpo = pagina_para_dict(resultado, atendimento_com_assistido)
    corpo["resumo"] = resumo
    return jsonify(corpo), 200