import os

import pytest
from sqlalchemy.engine import make_url

from app import create_app
from app.extensions import db
from app.models.usuario import (
    PERFIL_ALUNO,
    PERFIL_ASSISTIDO,
    PERFIL_GESTAO,
    PERFIL_PROFESSOR,
    Aluno,
    Assistido,
    Professor,
    Usuario,
)
from config import Config

# Banco exclusivo dos testes: o conftest apaga e recria as tabelas dele.
URL_TESTE = os.getenv(
    "TEST_DATABASE_URL", "mysql+pymysql://sgpj:sgpj@localhost:3307/sgpj_test"
)
SENHA = "Senha@123"


class ConfigTeste(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = URL_TESTE
    JWT_SECRET_KEY = "chave-so-para-testes-com-mais-de-32-caracteres"


@pytest.fixture
def app():
    if not (make_url(URL_TESTE).database or "").endswith("_test"):
        pytest.exit(
            "TEST_DATABASE_URL deve apontar para um banco cujo nome termine em _test "
            "(os testes apagam todas as tabelas dele).",
            returncode=2,
        )
    app = create_app(ConfigTeste)
    with app.app_context():
        db.drop_all()  # limpa sobras de uma execução interrompida
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def usuarios(app):
    """Um usuário de cada perfil. Devolve {perfil: Usuario}."""

    def novo(nome, email, perfil):
        usuario = Usuario(nome=nome, email=email, perfil=perfil, primeiro_acesso=False)
        usuario.set_senha(SENHA)
        db.session.add(usuario)
        db.session.flush()
        return usuario

    maria = novo("Maria Assistida", "assistido@sgpj.local", PERFIL_ASSISTIDO)
    pedro = novo("Pedro Aluno", "aluno@sgpj.local", PERFIL_ALUNO)
    ana = novo("Ana Professora", "professor@sgpj.local", PERFIL_PROFESSOR)
    carlos = novo("Carlos Coordenador", "gestao@sgpj.local", PERFIL_GESTAO)
    db.session.add_all([
        Assistido(usuario_id=maria.id, cpf="111.444.777-35", telefone="(83) 99999-0001"),
        Aluno(usuario_id=pedro.id, matricula="20260001", periodo=6),
        Professor(usuario_id=ana.id, matricula="P0001"),
    ])
    db.session.commit()
    return {
        PERFIL_ASSISTIDO: maria, PERFIL_ALUNO: pedro,
        PERFIL_PROFESSOR: ana, PERFIL_GESTAO: carlos,
    }