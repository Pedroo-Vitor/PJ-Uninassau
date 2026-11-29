from flask import Blueprint, g, jsonify, request

from ..auth import login_required
from ..schemas.usuario import usuario_para_dict
from ..models.usuario import PERFIS
from ..services.auth_service import (
    ContaInativa, CredenciaisInvalidas, PerfilIncorreto, autenticar, gerar_token,
)

bp = Blueprint("auth", __name__)


@bp.post("/auth/login")
def login():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify(erro="Envie um JSON com identificador e senha."), 400
    # "email" continua aceito como apelido antigo de "identificador".
    identificador = dados.get("identificador", dados.get("email"))
    senha, perfil = dados.get("senha"), dados.get("perfil")
    if (
        not isinstance(identificador, str) or not identificador.strip()
        or not isinstance(senha, str) or not senha
    ):
        return jsonify(erro="Informe matrícula ou CPF e a senha."), 400
    if perfil is not None and perfil not in PERFIS:
        return jsonify(erro="Perfil inválido."), 400
    try:
        usuario = autenticar(identificador, senha, perfil)
    except CredenciaisInvalidas:
        return jsonify(erro="Matrícula/CPF ou senha inválidos."), 401
    except ContaInativa:
        return jsonify(erro="Conta desativada. Procure a equipe da Prática Jurídica."), 403
    except PerfilIncorreto:
        return jsonify(erro="O perfil selecionado não corresponde a esta conta."), 403
    return jsonify(access_token=gerar_token(usuario), usuario=usuario_para_dict(usuario)), 200


@bp.get("/auth/me")
@login_required
def me():
    return jsonify(usuario=usuario_para_dict(g.usuario_atual)), 200