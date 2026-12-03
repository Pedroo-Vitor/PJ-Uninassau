from flask import Blueprint, g, jsonify, request

from ..auth import login_required, role_required
from ..schemas.caso import (
    AtendimentoCriarSchema,
    CasoAbrirSchema,
    DefinirProfessorSchema,
    SituacaoSchema,
    VincularAlunoSchema,
    atendimento_detalhe,
    atendimento_para_dict,
    caso_detalhe,
    caso_resumo,
    historico_para_dict,
)
from ..services import atendimento_service, caso_service
from ..services.visibilidade import obter_caso_visivel
from .utils import corpo_json, filtro_periodo, pagina_para_dict, paginacao

bp = Blueprint("casos", __name__)


@bp.get("/casos")
@login_required
def listar():
    pagina, por_pagina = paginacao()
    de, ate = filtro_periodo()
    resultado, contagens = caso_service.listar_casos(
        g.usuario_atual,
        situacao=request.args.get("situacao") or None,
        q=request.args.get("q", "").strip()[:100],
        assistido_id=request.args.get("assistido_id", type=int),
        aluno_id=request.args.get("aluno_id", type=int),
        professor_id=request.args.get("professor_id", type=int),
        de=de,
        ate=ate,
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
@role_required("aluno", "professor")
def registrar_atendimento(caso_id):
    dados = AtendimentoCriarSchema().load(corpo_json())
    atendimento = atendimento_service.registrar_atendimento(g.usuario_atual, caso_id, dados)
    return jsonify(atendimento=atendimento_para_dict(atendimento)), 201

# --- Abertura, vínculos e situação ----------------------------------------------------

@bp.post("/casos")
@role_required("gestao")
def abrir():
    dados = CasoAbrirSchema().load(corpo_json())
    caso = caso_service.abrir_caso(g.usuario_atual, dados)
    return jsonify(caso=caso_detalhe(caso)), 201


@bp.post("/casos/<int:caso_id>/alunos")
@role_required("gestao")
def vincular_aluno(caso_id):
    dados = VincularAlunoSchema().load(corpo_json())
    caso = caso_service.vincular_aluno(g.usuario_atual, caso_id, dados)
    return jsonify(caso=caso_detalhe(caso)), 201

@bp.delete("/casos/<int:caso_id>/alunos/<int:aluno_id>")
@role_required("gestao")
def desvincular_aluno(caso_id, aluno_id):
    caso = caso_service.desvincular_aluno(g.usuario_atual, caso_id, aluno_id)
    return jsonify(caso=caso_detalhe(caso)), 200

@bp.put("/casos/<int:caso_id>/professor")
@role_required("gestao")
def definir_professor(caso_id):
    dados = DefinirProfessorSchema().load(corpo_json())
    caso = caso_service.definir_professor(g.usuario_atual, caso_id, dados)
    return jsonify(caso=caso_detalhe(caso)), 200


@bp.patch("/casos/<int:caso_id>/situacao")
@role_required("professor", "gestao")  # aluno e assistido: 403 (Aluno RN-05)
def alterar_situacao(caso_id):
    dados = SituacaoSchema().load(corpo_json())
    caso = caso_service.alterar_situacao(g.usuario_atual, caso_id, dados)
    return jsonify(caso=caso_detalhe(caso)), 200


@bp.get("/casos/<int:caso_id>/historico")
@role_required("professor", "gestao")
def historico(caso_id):
    itens = [historico_para_dict(h) for h in caso_service.listar_historico(g.usuario_atual, caso_id)]
    return jsonify(itens=itens, total=len(itens)), 200