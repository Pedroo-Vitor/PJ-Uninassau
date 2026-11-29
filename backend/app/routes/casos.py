from flask import Blueprint, g, jsonify, request

from ..auth import login_required, role_required
from ..schemas.caso import (
    AtendimentoCriarSchema,
    atendimento_detalhe,
    atendimento_para_dict,
    caso_detalhe,
    caso_resumo,
)
from ..services import atendimento_service, caso_service
from ..services.visibilidade import obter_caso_visivel
from .utils import corpo_json, pagina_para_dict, paginacao

bp = Blueprint("casos", __name__)


@bp.get("/casos")
@login_required
def listar():
    pagina, por_pagina = paginacao()
    resultado, contagens = caso_service.listar_casos(
        g.usuario_atual,
        situacao=request.args.get("situacao") or None,
        q=request.args.get("q", "").strip()[:100],
        pagina=pagina,
        por_pagina=por_pagina,
    )
    corpo = pagina_para_dict(resultado, caso_resumo)
    corpo["contagens"] = contagens
    return jsonify(corpo), 200


@bp.get("/casos/<int:caso_id>")
@login_required
def detalhar(caso_id):
    return jsonify(caso=caso_detalhe(obter_caso_visivel(g.usuario_atual, caso_id))), 200

@bp.get("/casos/<int:caso_id>/atendimentos")
@login_required
def listar_atendimentos(caso_id):
    pagina, por_pagina = paginacao()
    resultado = atendimento_service.listar_atendimentos(
        g.usuario_atual, caso_id,
        periodo=request.args.get("periodo") or None,
        pagina=pagina, por_pagina=por_pagina,
    )
    return jsonify(pagina_para_dict(resultado, atendimento_para_dict)), 200


@bp.get("/casos/<int:caso_id>/atendimentos/<int:atendimento_id>")
@login_required
def detalhar_atendimento(caso_id, atendimento_id):
    atendimento = atendimento_service.obter_atendimento(g.usuario_atual, caso_id, atendimento_id)
    return jsonify(atendimento=atendimento_detalhe(atendimento)), 200


@bp.post("/casos/<int:caso_id>/atendimentos")
@role_required("aluno")
def registrar_atendimento(caso_id):
    dados = AtendimentoCriarSchema().load(corpo_json())
    atendimento = atendimento_service.registrar_atendimento(g.usuario_atual, caso_id, dados)
    return jsonify(atendimento=atendimento_para_dict(atendimento)), 201