from flask import Blueprint, g, jsonify, request

from ..auth import role_required
from ..schemas.assistido import (
    CAMPOS_RESTRITOS_ASSISTIDO,
    AssistidoAtualizarSchema,
    AssistidoContatoSchema,
    AssistidoCriarSchema,
    assistido_para_dict,
)
from ..services import assistido_service as svc
from ..services.erros import Proibido
from .utils import corpo_json, filtro_bool, pagina_para_dict, paginacao

bp = Blueprint("assistidos", __name__)


# --- Gestão -----------------------------------------------------------------

@bp.post("/assistidos")
@role_required("gestao")
def criar():
    dados = AssistidoCriarSchema().load(corpo_json())
    assistido, senha_temporaria = svc.criar_assistido(dados)
    corpo = {"assistido": assistido_para_dict(assistido)}
    if senha_temporaria:
        corpo["senha_temporaria"] = senha_temporaria  # exibida só nesta resposta
    return jsonify(corpo), 201


@bp.get("/assistidos")
@role_required("gestao")
def listar():
    pagina, por_pagina = paginacao()
    resultado = svc.listar_assistidos(
        q=request.args.get("q", "").strip()[:100],
        ativo=filtro_bool("ativo"),
        pagina=pagina,
        por_pagina=por_pagina,
    )
    return jsonify(pagina_para_dict(resultado, assistido_para_dict)), 200


@bp.get("/assistidos/<int:assistido_id>")
@role_required("gestao")
def detalhar(assistido_id):
    return jsonify(assistido=assistido_para_dict(svc.obter_assistido(assistido_id))), 200


@bp.patch("/assistidos/<int:assistido_id>")
@role_required("gestao")
def atualizar(assistido_id):
    assistido = svc.obter_assistido(assistido_id)
    dados = AssistidoAtualizarSchema().load(corpo_json())
    svc.atualizar_assistido(assistido, dados)
    return jsonify(assistido=assistido_para_dict(assistido)), 200


@bp.delete("/assistidos/<int:assistido_id>")
@role_required("gestao")
def desativar(assistido_id):
    assistido = svc.desativar_assistido(svc.obter_assistido(assistido_id))
    return jsonify(assistido=assistido_para_dict(assistido)), 200


# --- Assistido (próprio cadastro) ---------------------------------------------

@bp.get("/assistidos/me")
@role_required("assistido")
def meu_cadastro():
    assistido = svc.obter_assistido_do_usuario(g.usuario_atual)
    return jsonify(assistido=assistido_para_dict(assistido)), 200


@bp.patch("/assistidos/me")
@role_required("assistido")
def atualizar_meu_contato():
    corpo = corpo_json()
    restritos = sorted(set(corpo) & CAMPOS_RESTRITOS_ASSISTIDO)
    if restritos:
        raise Proibido(
            "Estes dados só podem ser alterados pela equipe da Prática Jurídica: "
            + ", ".join(restritos)
            + "."
        )
    dados = AssistidoContatoSchema().load(corpo)
    assistido = svc.obter_assistido_do_usuario(g.usuario_atual)
    svc.atualizar_contato(assistido, dados)
    return jsonify(assistido=assistido_para_dict(assistido)), 200