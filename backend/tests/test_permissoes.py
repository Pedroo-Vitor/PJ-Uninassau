"""Matriz de permissões por perfil (RN-02, RN-03 e RN-05) e restrições da gestão."""
import pytest

from tests.apoio import (
    ALUNO, ASSISTIDO, BRUNO, GESTAO, JOAO, LUCAS, PROFESSOR, entrar, montar_cenario,
)


@pytest.fixture
def cenario(usuarios):
    return montar_cenario(usuarios)


def ids_visiveis(client, credencial):
    corpo = client.get("/api/casos?por_pagina=100", headers=entrar(client, credencial)).get_json()
    return {c["id"] for c in corpo["itens"]}


# --- Aluno ---------------------------------------------------------------------

def test_aluno_nao_acessa_caso_de_outro(client, cenario):
    pedro = entrar(client, ALUNO)
    assert ids_visiveis(client, ALUNO) == {cenario.a, cenario.c}
    for sufixo in ("", "/atendimentos", "/atividades", "/documentos", "/prazos", "/orientacoes"):
        resposta = client.get(f"/api/casos/{cenario.b}{sufixo}", headers=pedro)
        assert resposta.status_code == 404, sufixo  # 404: nem revela que o caso existe


def test_aluno_nao_encerra_caso(client, cenario):
    pedro = entrar(client, ALUNO)
    resposta = client.patch(
        f"/api/casos/{cenario.a}/situacao", headers=pedro,
        json={"situacao": "encerrado", "justificativa": "Tentativa do aluno."},
    )
    assert resposta.status_code == 403
    caso = client.get(f"/api/casos/{cenario.a}", headers=pedro).get_json()["caso"]
    assert caso["situacao"] == "em_andamento"


def test_aluno_nao_faz_vinculos(client, cenario):
    pedro = entrar(client, ALUNO)
    assert client.post(f"/api/casos/{cenario.a}/alunos", headers=pedro,
                       json={"aluno_id": cenario.lucas}).status_code == 403
    assert client.delete(f"/api/casos/{cenario.a}/alunos/{cenario.pedro}",
                         headers=pedro).status_code == 403


# --- Assistido -----------------------------------------------------------------

def test_assistido_ve_so_o_proprio(client, cenario):
    assert ids_visiveis(client, ASSISTIDO) == {cenario.a}
    assert ids_visiveis(client, JOAO) == {cenario.b, cenario.c}
    maria = entrar(client, ASSISTIDO)
    assert client.get(f"/api/casos/{cenario.b}", headers=maria).status_code == 404
    assert client.get(f"/api/casos/{cenario.b}/atendimentos", headers=maria).status_code == 404


# --- Professor -----------------------------------------------------------------

def test_professor_ve_so_os_supervisionados(client, cenario):
    assert ids_visiveis(client, PROFESSOR) == {cenario.a, cenario.c}
    assert ids_visiveis(client, BRUNO) == {cenario.b}
    ana = entrar(client, PROFESSOR)
    assert client.get(f"/api/casos/{cenario.b}", headers=ana).status_code == 404
    resposta = client.patch(
        f"/api/casos/{cenario.b}/situacao", headers=ana,
        json={"situacao": "encerrado", "justificativa": "Caso de outro professor."},
    )
    assert resposta.status_code == 404


# --- Gestão --------------------------------------------------------------------

def test_gestao_ve_todos(client, cenario):
    assert ids_visiveis(client, GESTAO) == {cenario.a, cenario.b, cenario.c}


@pytest.mark.parametrize("recurso", ["atendimentos", "atividades", "orientacoes", "documentos"])
def test_gestao_nao_registra_no_caso(client, cenario, recurso):
    """A gestão só registra o atendimento inicial; dentro do caso quem atua é aluno e professor."""
    resposta = client.post(f"/api/casos/{cenario.a}/{recurso}", headers=entrar(client, GESTAO), json={})
    assert resposta.status_code == 403


def test_gestao_nao_valida_atividade(client, cenario):
    resposta = client.post(f"/api/casos/{cenario.a}/atividades/1/validar",
                           headers=entrar(client, GESTAO), json={})
    assert resposta.status_code == 403


def test_desvincular_aluno(client, cenario):
    gestao = entrar(client, GESTAO)
    # Lucas é o único aluno do caso B: não pode sair sem substituto.
    unico = client.delete(f"/api/casos/{cenario.b}/alunos/{cenario.lucas}", headers=gestao)
    assert unico.status_code == 409

    assert client.post(f"/api/casos/{cenario.b}/alunos", headers=gestao,
                       json={"aluno_id": cenario.pedro}).status_code == 201
    resposta = client.delete(f"/api/casos/{cenario.b}/alunos/{cenario.lucas}", headers=gestao)
    assert resposta.status_code == 200, resposta.get_json()
    assert [a["id"] for a in resposta.get_json()["caso"]["alunos"]] == [cenario.pedro]

    # Sem vínculo, o Lucas deixa de enxergar o caso.
    assert client.get(f"/api/casos/{cenario.b}", headers=entrar(client, LUCAS)).status_code == 404
    historico = client.get(f"/api/casos/{cenario.b}/historico", headers=gestao).get_json()["itens"]
    assert "aluno_desvinculado" in [h["acao"] for h in historico]

    nao_vinculado = client.delete(f"/api/casos/{cenario.b}/alunos/{cenario.lucas}", headers=gestao)
    assert nao_vinculado.status_code == 404


def test_nao_desvincula_em_caso_encerrado(client, cenario):
    resposta = client.delete(f"/api/casos/{cenario.c}/alunos/{cenario.lucas}",
                             headers=entrar(client, GESTAO))
    assert resposta.status_code == 409


# --- Painel --------------------------------------------------------------------

def test_painel_exige_login(client, cenario):
    assert client.get("/api/dashboard").status_code == 401


@pytest.mark.parametrize("credencial", [ALUNO, PROFESSOR, ASSISTIDO])
def test_painel_so_da_gestao(client, cenario, credencial):
    assert client.get("/api/dashboard", headers=entrar(client, credencial)).status_code == 403