from datetime import date, datetime, time, timedelta
from types import SimpleNamespace

import pytest

from app.extensions import db
from app.models.caso import Atividade, Caso, Historico, Orientacao, Prazo
from app.models.usuario import Aluno, Professor, Usuario

SENHA = "Senha@123"  # a mesma criada pela fixture "usuarios"
ALUNO = ("20260001", "aluno")          # Pedro
LUCAS = ("20260002", "aluno")
PROFESSOR = ("P0001", "professor")     # Ana
OUTRO_PROF = ("P0002", "professor")    # Bruno
GESTAO = ("gestao@sgpj.local", "gestao")
ASSISTIDO = ("111.444.777-35", "assistido")


def entrar(client, credencial):
    identificador, perfil = credencial
    resposta = client.post(
        "/api/auth/login",
        json={"identificador": identificador, "senha": SENHA, "perfil": perfil},
    )
    return {"Authorization": f"Bearer {resposta.get_json()['access_token']}"}


def _novo_usuario(nome, email, perfil):
    usuario = Usuario(nome=nome, email=email, perfil=perfil, primeiro_acesso=False)
    usuario.set_senha(SENHA)
    db.session.add(usuario)
    db.session.flush()
    return usuario


@pytest.fixture
def cenario(usuarios):
    """Caso da Ana com Pedro e Lucas; Gabriel (aluno fora do caso); caso alheio do Bruno."""
    maria = usuarios["assistido"].assistido
    pedro = usuarios["aluno"].aluno
    ana = usuarios["professor"].professor

    lucas = Aluno(usuario_id=_novo_usuario("Lucas Almeida", "lucas@sgpj.local", "aluno").id,
                  matricula="20260002", periodo=6)
    gabriel = Aluno(usuario_id=_novo_usuario("Gabriel Santos", "gabriel@sgpj.local", "aluno").id,
                    matricula="20260003", periodo=6)
    bruno = Professor(usuario_id=_novo_usuario("Bruno Professor", "bruno@sgpj.local", "professor").id,
                      matricula="P0002")
    db.session.add_all([lucas, gabriel, bruno])
    db.session.flush()

    caso = Caso(titulo="Ação de Alimentos e Guarda", numero_processo="2026.0841-A",
                situacao="em_andamento", assistido_id=maria.id, professor_id=ana.id,
                alunos=[pedro, lucas])
    alheio = Caso(titulo="Pensão por Morte", numero_processo="2026.0999-B",
                  situacao="em_andamento", assistido_id=maria.id, professor_id=bruno.id,
                  alunos=[lucas])
    db.session.add_all([caso, alheio])
    db.session.commit()
    return SimpleNamespace(caso=caso.id, alheio=alheio.id, pedro=pedro.id,
                           lucas=lucas.id, gabriel=gabriel.id, ana=ana.id)


def corpo_atividade(cenario, **extra):
    base = {
        "titulo": "Elaborar petição inicial",
        "descricao": "Elaborar a petição inicial com base nas informações do caso.",
        "observacao": "Confira o modelo antes de iniciar.",
        "aluno_id": cenario.pedro,
        "prazo": (date.today() + timedelta(days=10)).isoformat(),
    }
    base.update(extra)
    return base


def criar(client, cenario, cred=PROFESSOR, caso=None, **extra):
    return client.post(
        f"/api/casos/{caso or cenario.caso}/atividades",
        json=corpo_atividade(cenario, **extra),
        headers=entrar(client, cred),
    )


def url(cenario, atividade):
    return f"/api/casos/{cenario.caso}/atividades/{atividade['id']}"


ENTREGA = {"resposta": "Elaborei a petição inicial com os fatos e os pedidos."}


# --- Criação ------------------------------------------------------------------------

def test_professor_cria_atividade_e_o_prazo_nasce_junto(client, cenario):
    resposta = criar(client, cenario)
    assert resposta.status_code == 201
    atividade = resposta.get_json()["atividade"]
    assert atividade["status"] == "pendente"
    assert atividade["situacao_prazo"] == "no_prazo"

    prazos = client.get(f"/api/casos/{cenario.caso}/prazos",
                        headers=entrar(client, PROFESSOR)).get_json()["itens"]
    assert [p["atividade_id"] for p in prazos] == [atividade["id"]]

    registros = db.session.scalars(
        db.select(Historico).filter_by(caso_id=cenario.caso, acao="atividade_criada")
    ).all()
    assert len(registros) == 1


@pytest.mark.parametrize("credencial", [ALUNO, ASSISTIDO])
def test_so_professor_cria_atividade(client, cenario, credencial):
    assert criar(client, cenario, cred=credencial).status_code == 403


def test_professor_de_outro_caso_nao_cria_nem_valida(client, cenario):
    assert criar(client, cenario, cred=OUTRO_PROF).status_code == 404

    atividade = criar(client, cenario).get_json()["atividade"]
    client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=entrar(client, ALUNO))
    resposta = client.post(f"{url(cenario, atividade)}/validar", json={"resultado": "validada"},
                           headers=entrar(client, OUTRO_PROF))
    assert resposta.status_code == 404


def test_aluno_precisa_estar_vinculado_ao_caso(client, cenario):
    for aluno_id in (cenario.gabriel, 99999):
        resposta = criar(client, cenario, aluno_id=aluno_id)
        assert resposta.status_code == 400
        assert "aluno_id" in resposta.get_json()["detalhes"]


@pytest.mark.parametrize(
    "extra",
    [
        {"titulo": ""},
        {"descricao": "x"},
        {"prazo": (date.today() - timedelta(days=1)).isoformat()},
        {"prazo": "31/12/2026"},
        {"aluno_id": None},
    ],
)
def test_atividade_com_dados_invalidos(client, cenario, extra):
    assert criar(client, cenario, **extra).status_code == 400


def test_nao_cria_atividade_em_caso_encerrado(client, cenario):
    db.session.get(Caso, cenario.caso).situacao = "encerrado"
    db.session.commit()
    assert criar(client, cenario).status_code == 409


# --- Ciclo: entregar, validar, devolver ----------------------------------------------

def test_ciclo_completo_da_atividade(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    aluno, prof = entrar(client, ALUNO), entrar(client, PROFESSOR)

    lista = client.get("/api/atividades", headers=aluno).get_json()
    assert [a["id"] for a in lista["itens"]] == [atividade["id"]]

    entregue = client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno)
    assert entregue.status_code == 200
    assert entregue.get_json()["atividade"]["status"] == "entregue"
    concluidos = client.get(f"/api/casos/{cenario.caso}/prazos?situacao=concluidos", headers=aluno)
    assert concluidos.get_json()["total"] == 1  # entregar conclui o prazo

    validada = client.post(f"{url(cenario, atividade)}/validar", json={"resultado": "validada"}, headers=prof)
    assert validada.status_code == 200
    assert validada.get_json()["atividade"]["status"] == "validada"

    assert client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno).status_code == 409


def test_aluno_nao_valida_a_propria_atividade(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    aluno = entrar(client, ALUNO)
    client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno)
    resposta = client.post(f"{url(cenario, atividade)}/validar", json={"resultado": "validada"}, headers=aluno)
    assert resposta.status_code == 403


def test_professor_nao_entrega_atividade(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    resposta = client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA,
                           headers=entrar(client, PROFESSOR))
    assert resposta.status_code == 403


def test_nao_valida_atividade_que_nao_foi_entregue(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    resposta = client.post(f"{url(cenario, atividade)}/validar", json={"resultado": "validada"},
                           headers=entrar(client, PROFESSOR))
    assert resposta.status_code == 409


def test_entrega_exige_descricao_do_trabalho(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    resposta = client.post(f"{url(cenario, atividade)}/entregar", json={"resposta": " "},
                           headers=entrar(client, ALUNO))
    assert resposta.status_code == 400


def test_devolver_para_revisao_exige_comentario_e_gera_orientacao(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    aluno, prof = entrar(client, ALUNO), entrar(client, PROFESSOR)
    client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno)

    sem_comentario = client.post(f"{url(cenario, atividade)}/validar",
                                 json={"resultado": "revisao"}, headers=prof)
    assert sem_comentario.status_code == 400
    assert "comentario" in sem_comentario.get_json()["detalhes"]

    novo_prazo = (date.today() + timedelta(days=5)).isoformat()
    devolvida = client.post(
        f"{url(cenario, atividade)}/validar",
        json={"resultado": "revisao", "comentario": "Reveja os fundamentos legais.", "novo_prazo": novo_prazo},
        headers=prof,
    )
    assert devolvida.status_code == 200
    corpo = devolvida.get_json()["atividade"]
    assert corpo["status"] == "revisao" and corpo["prazo"] == novo_prazo

    orientacoes = client.get(f"/api/casos/{cenario.caso}/orientacoes", headers=aluno).get_json()
    assert orientacoes["total"] == 1
    assert "Reveja" in orientacoes["itens"][0]["texto"]
        # A orientação da devolução vai só para quem fez a atividade
    assert [d["nome"] for d in orientacoes["itens"][0]["destinatarios"]] == ["Pedro Aluno"]# Pedro e Lucas

    reentrega = client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno)
    assert reentrega.status_code == 200


def test_desfazer_entrega_so_nas_primeiras_24h(client, cenario):
    atividade = criar(client, cenario).get_json()["atividade"]
    aluno = entrar(client, ALUNO)

    client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno)
    desfeita = client.post(f"{url(cenario, atividade)}/desfazer-entrega", headers=aluno)
    assert desfeita.status_code == 200
    assert desfeita.get_json()["atividade"]["status"] == "pendente"

    client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=aluno)
    db.session.get(Atividade, atividade["id"]).entregue_em = datetime.now() - timedelta(hours=25)
    db.session.commit()
    assert client.post(f"{url(cenario, atividade)}/desfazer-entrega", headers=aluno).status_code == 409


# --- Visibilidade -------------------------------------------------------------------

def test_aluno_nao_ve_nem_entrega_atividade_de_outro_aluno(client, cenario):
    atividade = criar(client, cenario, aluno_id=cenario.lucas).get_json()["atividade"]
    pedro = entrar(client, ALUNO)

    assert client.get("/api/atividades", headers=pedro).get_json()["total"] == 0
    assert client.get(url(cenario, atividade), headers=pedro).status_code == 404
    assert client.post(f"{url(cenario, atividade)}/entregar", json=ENTREGA, headers=pedro).status_code == 404
    assert client.get("/api/prazos", headers=pedro).get_json()["total"] == 0  # nem o prazo dela

    assert client.get("/api/atividades", headers=entrar(client, LUCAS)).get_json()["total"] == 1


def test_assistido_nao_acessa_atividades_nem_orientacoes(client, cenario):
    h = entrar(client, ASSISTIDO)
    assert client.get("/api/atividades", headers=h).status_code == 403
    assert client.get(f"/api/casos/{cenario.caso}/orientacoes", headers=h).status_code == 403


def test_gestao_ve_atividades_de_todos_os_casos(client, cenario):
    criar(client, cenario)
    assert client.get("/api/atividades", headers=entrar(client, GESTAO)).get_json()["total"] == 1


def test_filtros_e_contagens_das_atividades(client, cenario):
    criar(client, cenario)  # no prazo
    db.session.add_all([
        Atividade(caso_id=cenario.caso, aluno_id=cenario.pedro, titulo="Atrasada",
                  prazo=date.today() - timedelta(days=3), status="pendente"),
        Atividade(caso_id=cenario.caso, aluno_id=cenario.pedro, titulo="Feita",
                  prazo=date.today() - timedelta(days=9), status="validada"),
    ])
    db.session.commit()
    h = entrar(client, ALUNO)

    corpo = client.get("/api/atividades", headers=h).get_json()
    assert corpo["contagens"] == {
        "todos": 3, "no_prazo": 1, "entregue": 1, "fora_do_prazo": 1,
        "para_corrigir": 0,  # "Feita" já foi validada: não espera o professor
    }
    fora = client.get("/api/atividades?filtro=fora_do_prazo", headers=h).get_json()
    assert [a["titulo"] for a in fora["itens"]] == ["Atrasada"]
    assert fora["contagens"]["todos"] == 3  # contagens ignoram o filtro
    assert client.get("/api/atividades?filtro=xpto", headers=h).status_code == 400


# --- Orientações --------------------------------------------------------------------

def test_professor_registra_orientacao_e_aluno_consulta(client, cenario):
    corpo = {"titulo": "Verifiquem os atendimentos", "texto": "Complementem o histórico do atendimento."}
    criada = client.post(f"/api/casos/{cenario.caso}/orientacoes", json=corpo,
                         headers=entrar(client, PROFESSOR))
    assert criada.status_code == 201

    aluno = entrar(client, ALUNO)
    lista = client.get("/api/orientacoes", headers=aluno).get_json()
    assert [o["titulo"] for o in lista["itens"]] == ["Verifiquem os atendimentos"]
    detalhe = client.get(f"/api/casos/{cenario.caso}/orientacoes/{criada.get_json()['orientacao']['id']}",
                         headers=aluno)
    assert detalhe.status_code == 200
    assert detalhe.get_json()["orientacao"]["professor"]["nome"] == "Ana Professora"


def test_so_professor_registra_orientacao(client, cenario):
    corpo = {"titulo": "Teste", "texto": "Texto da orientação."}
    for credencial in (ALUNO, ASSISTIDO, GESTAO):
        resposta = client.post(f"/api/casos/{cenario.caso}/orientacoes", json=corpo,
                               headers=entrar(client, credencial))
        assert resposta.status_code == 403
    outro = client.post(f"/api/casos/{cenario.caso}/orientacoes", json=corpo,
                        headers=entrar(client, OUTRO_PROF))
    assert outro.status_code == 404


def test_orientacao_exige_titulo_e_texto(client, cenario):
    resposta = client.post(f"/api/casos/{cenario.caso}/orientacoes", json={},
                           headers=entrar(client, PROFESSOR))
    assert resposta.status_code == 400
    assert {"titulo", "texto"} <= set(resposta.get_json()["detalhes"])


def test_filtro_atuais_e_antigas_das_orientacoes(client, cenario):
    db.session.add_all([
        Orientacao(caso_id=cenario.caso, professor_id=cenario.ana, titulo="Antiga",
                   texto="Orientação de dois anos atrás.", criado_em=datetime.now() - timedelta(days=800)),
        Orientacao(caso_id=cenario.caso, professor_id=cenario.ana, titulo="Recente",
                   texto="Orientação recente.", criado_em=datetime.now()),
    ])
    db.session.commit()
    h = entrar(client, ALUNO)
    atuais = client.get("/api/orientacoes?periodo=atuais", headers=h).get_json()
    antigas = client.get("/api/orientacoes?periodo=antigos", headers=h).get_json()
    assert [o["titulo"] for o in atuais["itens"]] == ["Recente"]
    assert [o["titulo"] for o in antigas["itens"]] == ["Antiga"]
    assert client.get("/api/orientacoes?periodo=x", headers=h).status_code == 400


# --- Prazos / eventos ---------------------------------------------------------------

def test_prazos_vem_ordenados_por_data(client, cenario):
    criar(client, cenario, titulo="Segunda tarefa", prazo=(date.today() + timedelta(days=9)).isoformat())
    criar(client, cenario, titulo="Primeira tarefa", prazo=(date.today() + timedelta(days=2)).isoformat())
    itens = client.get(f"/api/casos/{cenario.caso}/prazos",
                       headers=entrar(client, PROFESSOR)).get_json()["itens"]
    assert [p["titulo"] for p in itens] == ["Entrega: Primeira tarefa", "Entrega: Segunda tarefa"]
    assert itens[0]["dias_restantes"] == 2


def test_assistido_ve_eventos_mas_nao_prazos_de_atividade(client, cenario):
    db.session.add(Prazo(caso_id=cenario.caso, descricao="Audiência de Conciliação",
                         data=date.today() + timedelta(days=5), hora=time(14, 0),
                         local="Fórum Rodolfo Aureliano - Sala 302", observacao="Levar documento com foto."))
    db.session.commit()
    criar(client, cenario)

    assistido = client.get("/api/prazos", headers=entrar(client, ASSISTIDO)).get_json()
    assert [p["titulo"] for p in assistido["itens"]] == ["Audiência de Conciliação"]
    assert assistido["itens"][0]["hora"] == "14:00"
    assert assistido["itens"][0]["dias_restantes"] == 5

    aluno = client.get("/api/prazos", headers=entrar(client, ALUNO)).get_json()
    assert aluno["total"] == 2  # o evento e a atividade dele


def test_evento_passado_vai_para_concluidos(client, cenario):
    db.session.add(Prazo(caso_id=cenario.caso, descricao="Audiência antiga",
                         data=date.today() - timedelta(days=10)))
    db.session.commit()
    h = entrar(client, ASSISTIDO)
    assert client.get("/api/prazos?situacao=concluidos", headers=h).get_json()["total"] == 1
    assert client.get("/api/prazos?situacao=proximos", headers=h).get_json()["total"] == 0
    assert client.get("/api/prazos?situacao=x", headers=h).status_code == 400