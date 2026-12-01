from flask import Blueprint, g, jsonify, request

from ..auth import login_required
from ..schemas.acompanhamento import prazo_para_dict
from ..services import prazo_service as svc
from .utils import pagina_para_dict, paginacao

bp = Blueprint("prazos", __name__)


@bp.get("/prazos")
@bp.get("/casos/<int:caso_id>/prazos")
@login_required
def listar(caso_id=None):
    pagina, por_pagina = paginacao()
    resultado, contagens = svc.listar_prazos(
        g.usuario_atual,
        caso_id=caso_id,
        situacao=request.args.get("situacao") or None,
        pagina=pagina,
        por_pagina=por_pagina,
    )
    corpo = pagina_para_dict(resultado, prazo_para_dict)
    corpo["contagens"] = contagens
    return jsonify(corpo), 200