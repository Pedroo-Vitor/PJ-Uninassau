"""Painel da gestão (GET /api/dashboard) e filtros de casos e atendimentos."""
from datetime import date, timedelta

import pytest

from tests.apoio import GESTAO, PROFESSOR, entrar, montar_cenario

HOJE = date.today()
SEMANA = f"de={(HOJE - timedelta(days=7)).isoformat()}&ate={HOJE.isoformat()}"


@pytest.fixture
def cenario(usuarios):
    return montar_cenario(usuarios)


@pytest.fixture
def gestao(client, cenario):
    return entrar(client, GESTAO)


# --- Painel --------------------------------------------------------------------

def test_painel_numeros(client, cenario, gestao):
    resposta = client.get(f"/api/dashboard?{SEMANA}", headers=gestao)
    assert resposta.status_code == 200, resposta.get_json()
    p = resposta.get_json()

    # Na última semana: triagem do caso A (5 dias), atendimento do Pedro (1) e triagem sem caso (2).
    assert p["atendimentos"]["no_periodo"] == 3
    assert p["casos"]["novos_no_periodo"] == 1  # só o caso A foi aberto na semana
    assert p["casos"]["por_situacao"] == {"em_andamento": 1, "pendente": 1, "encerrado": 1}
    assert p["casos"]["ativos"] == 1
    assert p["casos"]["encerrados"] == 1
    assert p["casos"]["todos"] == 3
    # Pendentes: "pendente" do A e "revisao" do B. A do caso encerrado C não conta.
    assert p["atividades_pendentes"] == 2
    # Próximos 7 dias e não concluídos, fora de caso encerrado: só a audiência do A.
    assert p["prazos_proximos"] == 1


def test_painel_casos_por_pessoa(client, cenario, gestao):
    p = client.get("/api/dashboard", headers=gestao).get_json()
    assert [(x["nome"], x["total"]) for x in p["casos_por_professor"]] == [
        ("Ana Professora", 2), ("Bruno Professor", 1),
    ]
    # Empate em 2: desempata pelo nome.
    assert [(x["nome"], x["total"]) for x in p["casos_por_aluno"]] == [
        ("Lucas Almeida", 2), ("Pedro Aluno", 2),
    ]


def test_painel_por_mes_e_periodo_padrao(client, cenario, gestao):
    p = client.get("/api/dashboard", headers=gestao).get_json()
    assert p["periodo"] == {"de": HOJE.replace(day=1).isoformat(), "ate": HOJE.isoformat()}
    meses = p["atendimentos"]["por_mes"]
    assert len(meses) == 6
    assert meses[-1]["mes"] == HOJE.strftime("%Y-%m")
    assert sum(m["total"] for m in meses) == 5  # os 5 atendimentos cabem nos últimos 6 meses


@pytest.mark.parametrize("consulta", ["de=31/12/2026", "de=2026-12-10&ate=2026-12-01"])
def test_painel_periodo_invalido(client, cenario, gestao, consulta):
    resposta = client.get(f"/api/dashboard?{consulta}", headers=gestao)
    assert resposta.status_code == 400
    assert "de" in resposta.get_json()["detalhes"]


# --- Filtros de casos ----------------------------------------------------------

def ids(resposta):
    assert resposta.status_code == 200, resposta.get_json()
    return {c["id"] for c in resposta.get_json()["itens"]}


def test_filtro_de_casos_por_pessoa(client, cenario, gestao):
    assert ids(client.get(f"/api/casos?aluno_id={cenario.lucas}", headers=gestao)) == {cenario.b, cenario.c}
    assert ids(client.get(f"/api/casos?professor_id={cenario.ana}", headers=gestao)) == {cenario.a, cenario.c}
    assert ids(client.get(f"/api/casos?assistido_id={cenario.joao}", headers=gestao)) == {cenario.b, cenario.c}


def test_filtro_de_casos_por_periodo_de_abertura(client, cenario, gestao):
    de = (HOJE - timedelta(days=50)).isoformat()
    assert ids(client.get(f"/api/casos?de={de}&ate={HOJE.isoformat()}", headers=gestao)) == {cenario.a, cenario.b}


def test_filtros_combinados_e_contagens(client, cenario, gestao):
    resposta = client.get(f"/api/casos?professor_id={cenario.ana}&situacao=encerrado", headers=gestao)
    assert ids(resposta) == {cenario.c}
    # As contagens seguem os outros filtros, mas ignoram a situação escolhida.
    assert resposta.get_json()["contagens"] == {
        "todos": 2, "em_andamento": 1, "pendente": 0, "encerrado": 1,
    }


def test_filtro_nao_amplia_a_visibilidade(client, cenario):
    ana = entrar(client, PROFESSOR)
    assert ids(client.get(f"/api/casos?professor_id={cenario.bruno}", headers=ana)) == set()


def test_filtro_de_casos_com_data_invalida(client, cenario, gestao):
    assert client.get("/api/casos?de=ontem", headers=gestao).status_code == 400


# --- Filtros de atendimentos (histórico da gestão) ---------------------------------

def atendimentos(client, gestao, consulta=""):
    resposta = client.get(f"/api/atendimentos?por_pagina=100&{consulta}", headers=gestao)
    assert resposta.status_code == 200, resposta.get_json()
    return resposta.get_json()


def test_historico_sem_filtro_traz_tudo_com_o_caso(client, cenario, gestao):
    corpo = atendimentos(client, gestao)
    assert corpo["resumo"] == {"total": 5, "alunos_atuando": 2}
    casos = [a["caso"] for a in corpo["itens"]]
    assert None in casos  # a triagem sem caso
    assert {"id": cenario.a, "titulo": "Ação de Alimentos"} in casos


def test_historico_por_estudante_caso_situacao_e_periodo(client, cenario, gestao):
    assert atendimentos(client, gestao, f"aluno_id={cenario.lucas}")["resumo"] == {
        "total": 2, "alunos_atuando": 1,
    }
    # Caso A: triagem da gestão (sem aluno) + atendimento do Pedro.
    assert atendimentos(client, gestao, f"caso_id={cenario.a}")["resumo"] == {
        "total": 2, "alunos_atuando": 1,
    }
    encerrados = atendimentos(client, gestao, "situacao=encerrado")
    assert [a["caso"]["id"] for a in encerrados["itens"]] == [cenario.c]
    assert atendimentos(client, gestao, SEMANA)["resumo"] == {"total": 3, "alunos_atuando": 1}


def test_historico_ordenado_do_mais_recente(client, cenario, gestao):
    datas = [a["data"] for a in atendimentos(client, gestao)["itens"]]
    assert datas == sorted(datas, reverse=True)


@pytest.mark.parametrize("consulta", ["situacao=arquivado", "de=2026-13-01"])
def test_historico_com_filtro_invalido(client, cenario, gestao, consulta):
    assert client.get(f"/api/atendimentos?{consulta}", headers=gestao).status_code == 400