from flask import Blueprint, g, jsonify, request, send_file

from ..auth import login_required, role_required
from ..schemas.documento import documento_para_dict
from ..services import documento_service as svc

bp = Blueprint("documentos", __name__)


@bp.get("/casos/<int:caso_id>/documentos")
@login_required
def listar(caso_id):
    documentos = svc.listar_documentos(g.usuario_atual, caso_id)
    itens = [documento_para_dict(d, g.usuario_atual) for d in documentos]
    return jsonify(itens=itens, total=len(itens)), 200


@bp.post("/casos/<int:caso_id>/documentos")
@role_required("aluno", "assistido")
def anexar(caso_id):
    documento = svc.anexar_documento(g.usuario_atual, caso_id, request.files.get("arquivo"))
    return jsonify(documento=documento_para_dict(documento, g.usuario_atual)), 201


@bp.get("/casos/<int:caso_id>/documentos/<int:documento_id>/download")
@login_required
def baixar(caso_id, documento_id):
    documento, caminho = svc.caminho_para_download(g.usuario_atual, caso_id, documento_id)
    return send_file(
        caminho,
        mimetype=documento.tipo_mime or "application/octet-stream",
        as_attachment=True,
        download_name=documento.nome_original,
    )


@bp.delete("/casos/<int:caso_id>/documentos/<int:documento_id>")
@login_required
def remover(caso_id, documento_id):
    svc.remover_documento(g.usuario_atual, caso_id, documento_id)
    return jsonify(mensagem="Documento removido."), 200