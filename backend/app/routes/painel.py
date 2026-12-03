from flask import Blueprint, g, jsonify

from ..auth import role_required
from ..services import painel_service as svc

bp = Blueprint("painel", __name__)


@bp.get("/painel")
@role_required("professor", "gestao")
def painel():
    return jsonify(svc.painel(g.usuario_atual)), 200


@bp.get("/alunos/vinculados")
@role_required("professor", "gestao")
def alunos_vinculados():
    itens = svc.listar_alunos_vinculados(g.usuario_atual)
    return jsonify(itens=itens, total=len(itens)), 200