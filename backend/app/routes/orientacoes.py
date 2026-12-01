from flask import Blueprint, g, jsonify, request

from ..auth import role_required
from ..schemas.acompanhamento import OrientacaoCriarSchema, orientacao_para_dict
from ..services import orientacao_service as svc
from .utils import corpo_json, pagina_para_dict, paginacao

bp = Blueprint("orientacoes", __name__)


@bp.get("/orientacoes")
@bp.get("/casos/<int:caso_id>/orientacoes")
@role_required("aluno", "professor", "gestao")
def listar(caso_id=None):
    pagina, por_pagina = paginacao()
    resultado = svc.listar_orientacoes(
        g.usuario_atual,
        caso_id=caso_id,
        periodo=request.args.get("periodo") or None,
        pagina=pagina,
        por_pagina=por_pagina,
    )
    return jsonify(pagina_para_dict(resultado, orientacao_para_dict)), 200


@bp.get("/casos/<int:caso_id>/orientacoes/<int:orientacao_id>")
@role_required("aluno", "professor", "gestao")
def detalhar(caso_id, orientacao_id):
    orientacao = svc.obter_orientacao(g.usuario_atual, caso_id, orientacao_id)
    return jsonify(orientacao=orientacao_para_dict(orientacao)), 200


@bp.post("/casos/<int:caso_id>/orientacoes")
@role_required("professor")
def registrar(caso_id):
    dados = OrientacaoCriarSchema().load(corpo_json())
    orientacao = svc.registrar_orientacao(g.usuario_atual, caso_id, dados)
    return jsonify(orientacao=orientacao_para_dict(orientacao)), 201