from flask import Blueprint, g, jsonify, request

from ..auth import role_required
from ..schemas.usuario import (
    UsuarioAtualizarSchema,
    UsuarioCriarSchema,
    usuario_para_dict,
)
from ..services import usuario_service as svc
from .utils import corpo_json, filtro_bool, pagina_para_dict, paginacao

bp = Blueprint("usuarios", __name__)


@bp.post("/usuarios")
@role_required("gestao")
def criar():
    dados = UsuarioCriarSchema().load(corpo_json())
    usuario, senha_temporaria = svc.criar_usuario(dados)
    corpo = {"usuario": usuario_para_dict(usuario)}
    if senha_temporaria:
        corpo["senha_temporaria"] = senha_temporaria  # exibida só nesta resposta
    return jsonify(corpo), 201


@bp.get("/usuarios")
@role_required("gestao")
def listar():
    pagina, por_pagina = paginacao()
    resultado = svc.listar_usuarios(
        perfil=request.args.get("perfil") or None,
        ativo=filtro_bool("ativo"),
        q=request.args.get("q", "").strip()[:100],
        pagina=pagina,
        por_pagina=por_pagina,
    )
    return jsonify(pagina_para_dict(resultado, usuario_para_dict)), 200


@bp.get("/usuarios/<int:usuario_id>")
@role_required("gestao")
def detalhar(usuario_id):
    return jsonify(usuario=usuario_para_dict(svc.obter_usuario(usuario_id))), 200


@bp.patch("/usuarios/<int:usuario_id>")
@role_required("gestao")
def atualizar(usuario_id):
    usuario = svc.obter_usuario(usuario_id)
    dados = UsuarioAtualizarSchema().load(corpo_json())
    svc.atualizar_usuario(usuario, dados, g.usuario_atual)
    return jsonify(usuario=usuario_para_dict(usuario)), 200