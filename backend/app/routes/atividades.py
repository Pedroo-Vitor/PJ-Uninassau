from flask import Blueprint, g, jsonify, request

from ..auth import role_required
from ..schemas.acompanhamento import (
    AtividadeCriarSchema,
    EntregaSchema,
    ValidacaoSchema,
    atividade_detalhe,
    atividade_para_dict,
)
from ..services import atividade_service as svc
from .utils import corpo_json, pagina_para_dict, paginacao

bp = Blueprint("atividades", __name__)


@bp.get("/atividades")
@bp.get("/casos/<int:caso_id>/atividades")
@role_required("aluno", "professor", "gestao")
def listar(caso_id=None):
    pagina, por_pagina = paginacao()
    resultado, contagens = svc.listar_atividades(
        g.usuario_atual,
        caso_id=caso_id,
        filtro=request.args.get("filtro") or None,
        pagina=pagina,
        por_pagina=por_pagina,
    )
    corpo = pagina_para_dict(resultado, atividade_para_dict)
    corpo["contagens"] = contagens
    return jsonify(corpo), 200


@bp.get("/casos/<int:caso_id>/atividades/<int:atividade_id>")
@role_required("aluno", "professor", "gestao")
def detalhar(caso_id, atividade_id):
    atividade = svc.obter_atividade(g.usuario_atual, caso_id, atividade_id)
    return jsonify(atividade=atividade_detalhe(atividade)), 200


@bp.post("/casos/<int:caso_id>/atividades")
@role_required("professor")
def criar(caso_id):
    dados = AtividadeCriarSchema().load(corpo_json())
    atividade = svc.criar_atividade(g.usuario_atual, caso_id, dados)
    return jsonify(atividade=atividade_detalhe(atividade)), 201


@bp.post("/casos/<int:caso_id>/atividades/<int:atividade_id>/entregar")
@role_required("aluno")
def entregar(caso_id, atividade_id):
    dados = EntregaSchema().load(corpo_json())
    atividade = svc.entregar_atividade(g.usuario_atual, caso_id, atividade_id, dados)
    return jsonify(atividade=atividade_detalhe(atividade)), 200


@bp.post("/casos/<int:caso_id>/atividades/<int:atividade_id>/desfazer-entrega")
@role_required("aluno")
def desfazer_entrega(caso_id, atividade_id):
    atividade = svc.desfazer_entrega(g.usuario_atual, caso_id, atividade_id)
    return jsonify(atividade=atividade_detalhe(atividade)), 200


@bp.post("/casos/<int:caso_id>/atividades/<int:atividade_id>/validar")
@role_required("professor")
def validar(caso_id, atividade_id):
    dados = ValidacaoSchema().load(corpo_json())
    atividade = svc.validar_atividade(g.usuario_atual, caso_id, atividade_id, dados)
    return jsonify(atividade=atividade_detalhe(atividade)), 200