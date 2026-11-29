from flask import Blueprint, g, jsonify, request

from ..auth import login_required
from ..schemas.caso import caso_detalhe, caso_resumo
from ..services import caso_service
from ..services.visibilidade import obter_caso_visivel
from .utils import pagina_para_dict, paginacao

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