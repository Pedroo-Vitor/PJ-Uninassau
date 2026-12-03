"""Fluxo completo do caso (dia 5) e regras de situação, vínculos e abertura."""
from datetime import date, timedelta
from types import SimpleNamespace

import pytest

from app.extensions import db
from app.models.caso import Atendimento, Caso, Historico
from app.models.usuario import Aluno, Professor, Usuario

SENHA = "Senha@123"  # a mesma criada pela fixture "usuarios"
ALUNO = ("20260001", "aluno")          # Pedro
LUCAS = ("20260002", "aluno")
PROFESSOR = ("P0001", "professor")     # Ana
OUTRO_PROF = ("P0002", "professor")    # Bruno
GESTAO = ("gestao@sgpj.local", "gestao")
ASSISTIDO = ("111.444.777-35", "assistido")
ONTEM = (date.today() - timedelta(days=1)).isoformat()


def entrar(client, credencial):
    identificador, perfil = credencial
    resposta = client.post(
        "/api/auth/login",
        json={"identificador": identificador, "senha": SENHA, "perfil": perfil},
    )
    assert resposta.status_code == 200, resposta.get_json()
    return {"Authorization": f"Bearer {resposta.get_json()['access_token']}"}


def _novo_usuario(nome, email, perfil):
    usuario = Usuario(nome=nome, email=email, perfil=perfil, primeiro_acesso=False)
    usuario.set_senha(SENHA)
    db.session.add(usuario)
    db.session.flush()
    return usuario


def corpo_atendimento(**extra):
    base = {
        "assunto": "Triagem inicial",
        "descricao": "Primeira consulta para entender a situação familiar.",
        "participantes": "Assistida e equipe NPJ",
        "data": ONTEM,
        "hora_inicio": "09:00",
        "hora_termino": "09:40",
        "modalidade": "presencial",
        "local": "NPJ UNINASSAU - sala 401",
    }
    base.update(extra)
    return base


def ler_do_banco():
    """Encerra a transação da sessão do teste: no MySQL (REPEATABLE READ) ela poderia
    continuar vendo um retrato antigo, sem o que as requisições gravaram depois."""
    db.session.rollback()


def acoes_do_historico(caso_id):
    ler_do_banco()
    return [
        h.acao
        for h in db.session.scalars(
            db.select(Historico).where(Historico.caso_id == caso_id).order_by(Historico.id)
        )
    ]


@pytest.fixture
def cenario(usuarios):
    """Lucas (outro aluno), Bruno (outro professor) e um caso pronto da Ana com o Pedro."""
    maria = usuarios["assistido"].assistido
    pedro = usuarios["aluno"].aluno
    ana = usuarios["professor"].professor
    lucas = Aluno(usuario_id=_novo_usuario("Lucas Almeida", "lucas@sgpj.local", "aluno").id,
                  matricula="20260002", periodo=6)
    bruno = Professor(usuario_id=_novo_usuario("Bruno Professor", "bruno@sgpj.local", "professor").id,
                      matricula="P0002")
    db.session.add_all([lucas, bruno])
    db.session.flush()
    caso = Caso(titulo="Ação de Alimentos e Guarda", numero_processo="2026.0841-A",
                situacao="em_andamento", assistido_id=maria.id, professor_id=ana.id,
                alunos=[pedro], data_abertura=date.today() - timedelta(days=30))
    db.session.add(caso)
    db.session.commit()
    return SimpleNamespace(caso=caso.id, maria=maria.id, pedro=pedro.id, lucas=lucas.id,
                           ana=ana.id, bruno=bruno.id)


def novo_atendimento_inicial(client, cenario, **extra):
    resposta = client.post("/api/atendimentos",
                           json=corpo_atendimento(assistido_id=cenario.maria, **extra),
                           headers=entrar(client, GESTAO))
    assert resposta.status_code == 201, resposta.get_json()
    return resposta.get_json()["atendimento"]


def abrir_caso(client, atendimento_id, **extra):
    corpo = {"atendimento_id": atendimento_id, "titulo": "Revisão de Contrato",
             "area": "Direito Civil", **extra}
    return client.post("/api/casos", json=corpo, headers=entrar(client, GESTAO))


def situacao(client, caso_id, credencial, nova, **extra):
    corpo = {"situacao": nova, "justificativa": "Motivo registrado no teste.", **extra}
    return client.patch(f"/api/casos/{caso_id}/situacao", json=corpo,
                        headers=entrar(client, credencial))


# --- Fluxo completo ---------------------------------------------------------------------

def test_fluxo_completo_do_caso(client, usuarios, cenario):
    gestao = entrar(client, GESTAO)

    # 1. Assistido cadastrado pela gestão
    novo = client.post("/api/assistidos", headers=gestao, json={
        "nome": "Joana Assistida", "email": "joana@sgpj.local",
        "cpf": "123.456.789-09", "senha": SENHA,
    })
    assert novo.status_code == 201, novo.get_json()
    assistido_id = novo.get_json()["assistido"]["id"]

    # 2. Atendimento inicial, ainda sem caso
    atendimento = client.post("/api/atendimentos", headers=gestao,
                              json=corpo_atendimento(assistido_id=assistido_id))
    assert atendimento.status_code == 201, atendimento.get_json()
    atendimento_id = atendimento.get_json()["atendimento"]["id"]
    assert atendimento.get_json()["atendimento"]["caso_id"] is None
    sem_caso = client.get("/api/atendimentos?sem_caso=true", headers=gestao).get_json()
    assert atendimento_id in [a["id"] for a in sem_caso["itens"]]

    # 3. Caso aberto a partir do atendimento, em andamento
    aberto = abrir_caso(client, atendimento_id, numero_processo="2026.1001-X",
                        descricao="Revisão de cláusulas.", forum_vara="Vara Cível")
    assert aberto.status_code == 201, aberto.get_json()
    caso = aberto.get_json()["caso"]
    assert caso["situacao"] == "em_andamento"
    assert caso["assistido"]["nome"] == "Joana Assistida"
    assert caso["professor"] is None and caso["alunos"] == []
    ler_do_banco()
    assert db.session.get(Atendimento, atendimento_id).caso_id == caso["id"]

    # 4. Vínculos: aluno e professor
    vinculo = client.post(f"/api/casos/{caso['id']}/alunos", json={"aluno_id": cenario.pedro}, headers=gestao)
    assert vinculo.status_code == 201
    assert [a["nome"] for a in vinculo.get_json()["caso"]["alunos"]] == ["Pedro Aluno"]
    prof = client.put(f"/api/casos/{caso['id']}/professor", json={"professor_id": cenario.ana}, headers=gestao)
    assert prof.status_code == 200
    assert prof.get_json()["caso"]["professor"]["nome"] == "Ana Professora"

    # Visibilidade: professor e aluno agora enxergam o caso; a assistida também
    h_prof, h_aluno = entrar(client, PROFESSOR), entrar(client, ALUNO)
    assert client.get(f"/api/casos/{caso['id']}", headers=h_prof).status_code == 200
    assert client.get(f"/api/casos/{caso['id']}", headers=h_aluno).status_code == 200
    h_joana = entrar(client, ("123.456.789-09", "assistido"))
    casos_joana = client.get("/api/casos", headers=h_joana).get_json()["itens"]
    assert [c["id"] for c in casos_joana] == [caso["id"]]
    # O atendimento inicial aparece no histórico de atendimentos do caso
    atend_caso = client.get(f"/api/casos/{caso['id']}/atendimentos", headers=h_prof).get_json()
    assert [a["id"] for a in atend_caso["itens"]] == [atendimento_id]

    # 5. Atividade -> entrega -> validação
    atividade = client.post(f"/api/casos/{caso['id']}/atividades", headers=h_prof, json={
        "titulo": "Analisar o contrato", "descricao": "Apontar as cláusulas abusivas.",
        "aluno_id": cenario.pedro, "prazo": (date.today() + timedelta(days=7)).isoformat(),
    })
    assert atividade.status_code == 201, atividade.get_json()
    url = f"/api/casos/{caso['id']}/atividades/{atividade.get_json()['atividade']['id']}"
    entrega = client.post(f"{url}/entregar", json={"resposta": "Cláusulas 4 e 7 são abusivas."}, headers=h_aluno)
    assert entrega.status_code == 200
    para_corrigir = client.get("/api/atividades?filtro=para_corrigir", headers=h_prof).get_json()
    assert [a["titulo"] for a in para_corrigir["itens"]] == ["Analisar o contrato"]
    validada = client.post(f"{url}/validar", json={"resultado": "validada"}, headers=h_prof)
    assert validada.status_code == 200 and validada.get_json()["atividade"]["status"] == "validada"

    # 6. Aluno não altera a situação (RN-05)
    assert situacao(client, caso["id"], ALUNO, "encerrado").status_code == 403

    # 7. Professor deixa pendente; a gestão encerra com data
    assert situacao(client, caso["id"], PROFESSOR, "pendente").status_code == 200
    data_fim = date.today().isoformat()
    encerrado = situacao(client, caso["id"], GESTAO, "encerrado", data_encerramento=data_fim)
    assert encerrado.status_code == 200, encerrado.get_json()
    assert encerrado.get_json()["caso"]["situacao"] == "encerrado"
    assert encerrado.get_json()["caso"]["data_encerramento"] == data_fim

    # Histórico gravado em todas as etapas, na ordem
    assert acoes_do_historico(caso["id"]) == [
        "caso_aberto", "aluno_vinculado", "professor_definido", "atividade_criada",
        "atividade_entregue", "atividade_validada", "situacao_alterada", "situacao_alterada",
    ]
    historico = client.get(f"/api/casos/{caso['id']}/historico", headers=h_prof).get_json()
    assert historico["itens"][0]["descricao"].startswith("Pendente -> Encerrado. Motivo:")
    assert historico["itens"][0]["usuario"] == "Carlos Coordenador"

    # Caso encerrado bloqueia novas ações
    nova = client.post(f"/api/casos/{caso['id']}/atividades", headers=h_prof, json={
        "titulo": "Outra", "descricao": "Não deve ser criada.", "aluno_id": cenario.pedro,
        "prazo": (date.today() + timedelta(days=7)).isoformat(),
    })
    assert nova.status_code == 409


# --- Situação ---------------------------------------------------------------------------

@pytest.mark.parametrize("credencial", [ALUNO, ASSISTIDO])
def test_aluno_e_assistido_nao_alteram_situacao(client, cenario, credencial):
    assert situacao(client, cenario.caso, credencial, "pendente").status_code == 403
    ler_do_banco()
    assert db.session.get(Caso, cenario.caso).situacao == "em_andamento"


def test_professor_de_outro_caso_nao_altera_situacao(client, cenario):
    assert situacao(client, cenario.caso, OUTRO_PROF, "pendente").status_code == 404


def test_professor_encerra_com_a_data_de_hoje_mas_nao_reabre(client, cenario):
    encerrado = situacao(client, cenario.caso, PROFESSOR, "encerrado")
    assert encerrado.status_code == 200
    assert encerrado.get_json()["caso"]["data_encerramento"] == date.today().isoformat()

    reabrir = situacao(client, cenario.caso, PROFESSOR, "em_andamento")
    assert reabrir.status_code == 403
    reaberto = situacao(client, cenario.caso, GESTAO, "em_andamento")
    assert reaberto.status_code == 200
    assert reaberto.get_json()["caso"]["data_encerramento"] is None


def test_so_a_gestao_informa_data_de_encerramento(client, cenario):
    ontem = situacao(client, cenario.caso, PROFESSOR, "encerrado", data_encerramento=ONTEM)
    assert ontem.status_code == 403


@pytest.mark.parametrize("extra, campo", [
    ({"situacao": "arquivado"}, "situacao"),
    ({"justificativa": ""}, "justificativa"),
    ({"justificativa": "x" * 201}, "justificativa"),
    ({"situacao": "pendente", "data_encerramento": ONTEM}, "data_encerramento"),
    ({"situacao": "encerrado", "data_encerramento": (date.today() + timedelta(days=1)).isoformat()},
     "data_encerramento"),
])
def test_situacao_com_dados_invalidos(client, cenario, extra, campo):
    corpo = {"situacao": "encerrado", "justificativa": "Motivo registrado no teste.", **extra}
    resposta = client.patch(f"/api/casos/{cenario.caso}/situacao", json=corpo,
                            headers=entrar(client, GESTAO))
    assert resposta.status_code == 400
    assert campo in resposta.get_json()["detalhes"]


def test_encerramento_antes_da_abertura(client, cenario):
    antes = (date.today() - timedelta(days=40)).isoformat()  # o caso abriu há 30 dias
    resposta = situacao(client, cenario.caso, GESTAO, "encerrado", data_encerramento=antes)
    assert resposta.status_code == 400
    assert "data_encerramento" in resposta.get_json()["detalhes"]


def test_mesma_situacao_e_conflito(client, cenario):
    assert situacao(client, cenario.caso, PROFESSOR, "em_andamento").status_code == 409
    assert acoes_do_historico(cenario.caso) == []


# --- Atendimento inicial e abertura ---------------------------------------------------------

@pytest.mark.parametrize("credencial", [ALUNO, PROFESSOR, ASSISTIDO])
def test_so_gestao_registra_atendimento_inicial(client, cenario, credencial):
    resposta = client.post("/api/atendimentos", json=corpo_atendimento(assistido_id=cenario.maria),
                           headers=entrar(client, credencial))
    assert resposta.status_code == 403


def test_atendimento_inicial_valida_assistido_e_data(client, cenario):
    gestao = entrar(client, GESTAO)
    inexistente = client.post("/api/atendimentos", json=corpo_atendimento(assistido_id=9999), headers=gestao)
    assert inexistente.status_code == 404
    futuro = client.post("/api/atendimentos", headers=gestao, json=corpo_atendimento(
        assistido_id=cenario.maria, data=(date.today() + timedelta(days=1)).isoformat()))
    assert futuro.status_code == 400
    sem_assistido = client.post("/api/atendimentos", json=corpo_atendimento(), headers=gestao)
    assert "assistido_id" in sem_assistido.get_json()["detalhes"]


def test_atendimento_so_origina_um_caso(client, cenario):
    atendimento = novo_atendimento_inicial(client, cenario)
    assert abrir_caso(client, atendimento["id"]).status_code == 201
    assert abrir_caso(client, atendimento["id"]).status_code == 409


def test_abrir_caso_valida_atendimento_numero_e_campos(client, cenario):
    assert abrir_caso(client, 9999).status_code == 404
    atendimento = novo_atendimento_inicial(client, cenario)
    repetido = abrir_caso(client, atendimento["id"], numero_processo="2026.0841-A")
    assert repetido.status_code == 409
    sem_titulo = client.post("/api/casos", json={"atendimento_id": atendimento["id"]},
                             headers=entrar(client, GESTAO))
    assert sem_titulo.status_code == 400
    assert {"titulo", "area"} <= set(sem_titulo.get_json()["detalhes"])


@pytest.mark.parametrize("credencial", [ALUNO, PROFESSOR])
def test_so_gestao_abre_caso_e_faz_vinculos(client, cenario, credencial):
    h = entrar(client, credencial)
    assert client.post("/api/casos", json={"atendimento_id": 1, "titulo": "X", "area": "Y"},
                       headers=h).status_code == 403
    assert client.post(f"/api/casos/{cenario.caso}/alunos", json={"aluno_id": cenario.lucas},
                       headers=h).status_code == 403
    assert client.put(f"/api/casos/{cenario.caso}/professor", json={"professor_id": cenario.bruno},
                      headers=h).status_code == 403


# --- Vínculos -------------------------------------------------------------------------------

def test_vincular_aluno_regras(client, cenario):
    gestao = entrar(client, GESTAO)
    url = f"/api/casos/{cenario.caso}/alunos"
    assert client.post(url, json={"aluno_id": cenario.pedro}, headers=gestao).status_code == 409  # já está
    assert client.post(url, json={"aluno_id": 9999}, headers=gestao).status_code == 404
    assert client.post(url, json={"aluno_id": cenario.lucas}, headers=gestao).status_code == 201
    # Lucas passa a ver o caso
    assert client.get(f"/api/casos/{cenario.caso}", headers=entrar(client, LUCAS)).status_code == 200


def test_trocar_professor_muda_a_supervisao(client, cenario):
    gestao = entrar(client, GESTAO)
    url = f"/api/casos/{cenario.caso}/professor"
    assert client.put(url, json={"professor_id": cenario.ana}, headers=gestao).status_code == 409
    assert client.put(url, json={"professor_id": 9999}, headers=gestao).status_code == 404
    assert client.put(url, json={"professor_id": cenario.bruno}, headers=gestao).status_code == 200
    assert client.get(f"/api/casos/{cenario.caso}", headers=entrar(client, PROFESSOR)).status_code == 404
    assert client.get(f"/api/casos/{cenario.caso}", headers=entrar(client, OUTRO_PROF)).status_code == 200
    ler_do_banco()
    assert "Ana Professora -> Bruno Professor" in db.session.scalar(
        db.select(Historico.descricao).where(Historico.acao == "professor_definido")
    )


def test_nao_vincula_em_caso_encerrado(client, cenario):
    situacao(client, cenario.caso, GESTAO, "encerrado")
    gestao = entrar(client, GESTAO)
    assert client.post(f"/api/casos/{cenario.caso}/alunos", json={"aluno_id": cenario.lucas},
                       headers=gestao).status_code == 409
    assert client.put(f"/api/casos/{cenario.caso}/professor", json={"professor_id": cenario.bruno},
                      headers=gestao).status_code == 409


# --- Professor: painel, alunos, atendimento e orientação com destinatário ----------------------

def test_painel_e_alunos_vinculados_do_professor(client, cenario):
    gestao = entrar(client, GESTAO)
    client.post(f"/api/casos/{cenario.caso}/alunos", json={"aluno_id": cenario.lucas}, headers=gestao)
    h = entrar(client, PROFESSOR)
    painel = client.get("/api/painel", headers=h).get_json()
    assert painel["casos"]["todos"] == 1 and painel["casos"]["em_andamento"] == 1
    assert painel["alunos_vinculados"] == 2
    assert painel["atividades_para_corrigir"] == 0

    alunos = client.get("/api/alunos/vinculados", headers=h).get_json()
    assert [a["nome"] for a in alunos["itens"]] == ["Lucas Almeida", "Pedro Aluno"]
    assert alunos["itens"][0]["casos"][0]["id"] == cenario.caso

    outro = client.get("/api/painel", headers=entrar(client, OUTRO_PROF)).get_json()
    assert outro["casos"]["todos"] == 0 and outro["alunos_vinculados"] == 0
    assert client.get("/api/painel", headers=entrar(client, ALUNO)).status_code == 403


def test_professor_registra_atendimento_no_caso(client, cenario):
    corpo = corpo_atendimento(assunto="Orientação à assistida")
    resposta = client.post(f"/api/casos/{cenario.caso}/atendimentos", json=corpo,
                           headers=entrar(client, PROFESSOR))
    assert resposta.status_code == 201
    assert resposta.get_json()["atendimento"]["registrado_por"] == "Ana Professora"
    outro = client.post(f"/api/casos/{cenario.caso}/atendimentos", json=corpo,
                        headers=entrar(client, OUTRO_PROF))
    assert outro.status_code == 404


def test_orientacao_com_destinatario_escolhido(client, cenario):
    client.post(f"/api/casos/{cenario.caso}/alunos", json={"aluno_id": cenario.lucas},
                headers=entrar(client, GESTAO))
    prof = entrar(client, PROFESSOR)
    url = f"/api/casos/{cenario.caso}/orientacoes"

    so_pedro = client.post(url, headers=prof, json={
        "titulo": "Para o Pedro", "texto": "Revise a petição.", "aluno_ids": [cenario.pedro]})
    assert so_pedro.status_code == 201
    assert [d["nome"] for d in so_pedro.get_json()["orientacao"]["destinatarios"]] == ["Pedro Aluno"]
    para_todos = client.post(url, headers=prof, json={"titulo": "Para todos", "texto": "Reunião na sexta."})
    assert para_todos.get_json()["orientacao"]["para_todos"] is True

    def titulos(credencial):
        return [o["titulo"] for o in client.get(url, headers=entrar(client, credencial)).get_json()["itens"]]

    assert sorted(titulos(ALUNO)) == ["Para o Pedro", "Para todos"]
    assert titulos(LUCAS) == ["Para todos"]
    oculta = so_pedro.get_json()["orientacao"]["id"]
    assert client.get(f"{url}/{oculta}", headers=entrar(client, LUCAS)).status_code == 404

    fora = client.post(url, headers=prof, json={
        "titulo": "Aluno de fora", "texto": "Texto válido.", "aluno_ids": [9999]})
    assert fora.status_code == 400 and "aluno_ids" in fora.get_json()["detalhes"]