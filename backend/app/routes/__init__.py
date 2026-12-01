from flask import jsonify
from marshmallow import ValidationError

from ..services.erros import ErroNegocio
from .assistidos import bp as assistidos_bp
from .auth import bp as auth_bp
from .health import bp as health_bp
from .usuarios import bp as usuarios_bp
from .casos import bp as casos_bp
from .atividades import bp as atividades_bp
from .orientacoes import bp as orientacoes_bp
from .prazos import bp as prazos_bp


def _tratar_erro_negocio(erro):
    corpo = {"erro": erro.mensagem}
    if erro.detalhes:
        corpo["detalhes"] = erro.detalhes
    return jsonify(corpo), erro.status


def _tratar_erro_validacao(erro):
    return jsonify(erro="Dados inválidos.", detalhes=erro.messages), 400


def register_blueprints(app):
    app.register_blueprint(health_bp, url_prefix="/api")
    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(usuarios_bp, url_prefix="/api")
    app.register_blueprint(assistidos_bp, url_prefix="/api")
    app.register_error_handler(ErroNegocio, _tratar_erro_negocio)
    app.register_error_handler(ValidationError, _tratar_erro_validacao)
    app.register_blueprint(casos_bp, url_prefix="/api")
    app.register_blueprint(atividades_bp, url_prefix="/api")
    app.register_blueprint(orientacoes_bp, url_prefix="/api")
    app.register_blueprint(prazos_bp, url_prefix="/api")
    # depois: documentos, dashboard