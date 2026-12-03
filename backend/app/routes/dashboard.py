from flask import Blueprint, jsonify

from ..auth import role_required
from ..services import dashboard_service as svc
from .utils import filtro_periodo

bp = Blueprint("dashboard", __name__)


@bp.get("/dashboard")
@role_required("gestao")
def dashboard():
    """?de=AAAA-MM-DD&ate=AAAA-MM-DD (opcionais; padrão: mês atual até hoje)."""
    de, ate = filtro_periodo()
    return jsonify(svc.dashboard(de=de, ate=ate)), 200