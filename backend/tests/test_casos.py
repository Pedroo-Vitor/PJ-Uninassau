from datetime import date, datetime, timedelta
from types import SimpleNamespace

import pytest

from app.extensions import db
from app.models.caso import Atendimento, Caso, Historico
from app.models.usuario import Aluno, Assistido, Usuario

SENHA = "Senha@123"  # a mesma criada pela fixture "usuarios"
ALUNO = ("20260001", "aluno")
PROFESSOR = ("P0001", "professor")
GESTAO = ("gestao@sgpj.local", "gestao")
ASSISTIDO = ("111.444.777-35", "assistido")


def entrar(client, credencial):
    identificador, perfil = credencial
    resposta = client.post(
        "/api/auth/login",
        json={"identificador": identificador, "senha": SENHA, "perfil": perfil},
    )
    return {"Authorization": f"Bearer {resposta.get_json()['access_token']}"}


def corpo(**extra):
    base = {
        "assunto": "Protocolo da petição",
        "descricao": "Registrado o protocolo da petição inicial.",
        "participantes": "Pedro Aluno e Maria",
        "data": (date.today() - timedelta(days=1)).isoformat(),
        "hora_inicio": "15:00",
        "hora_termino": "15:40",
        "modalidade": "online",
        "local": "Google Meet",
    }
    base.update(extra)
    return base


@pytest.fixture
def cenario(usuarios):
    """3 casos: o do Pedro (em andamento), um encerrado dele, e um alheio (outro aluno e outro assistido)."""
    maria = usuarios["assistido"].assistido
    pedro = usuarios["aluno"].aluno
    ana = usuarios["professor"].professor

    u_lucas = Usuario(nome="Lucas Almeida", email="lucas@sgpj.local", perfil="aluno", primeiro_acesso=False)
    u_joao = Usuario(nome="João Assistido", email="joao@sgpj.local", perfil="assistido", primeiro_acesso=False)
    for u in (u_lucas, u_joao):
        u.set_senha(SENHA)
    db.session.add_all([u_lucas, u_joao])
    db.session.flush()
    lucas = Aluno(usuario_id=u_lucas.id, matricula="20260002", periodo=6)
    joao = Assistido(usuario_id=u_joao.id, cpf="529.982.247-25")
    db.session.add_all([lucas, joao])
    db.session.flush()

    meu = Caso(titulo="Ação de Alimentos e Guarda", numero_processo="2026.0841-A",
               situacao="em_andamento", assistido_id=maria.id, professor_id=ana.id, alunos=[pedro])
    encerrado = Caso(titulo="Indenização por Danos Morais", numero_processo="2026.0412-D",
                     situacao="encerrado", assistido_id=maria.id, professor_id=ana.id, alunos=[pedro])
    alheio = Caso(titulo="Pensão por Morte", numero_processo="2026.0999-B",
                  situacao="pendente", assistido_id=joao.id, alunos=[lucas])
    db.session.add_all([meu, encerrado, alheio])
    db.session.commit()
    return SimpleNamespace(meu=meu.id, encerrado=encerrado.id, alheio=alheio.id)


# --- Visibilidade -----------------------------------------------------------------

def titulos(resposta):
    return {c["titulo"] for c in resposta.get_json()["itens"]}


def test_listar_casos_exige_login(client, cenario):
    assert client.get("/api/casos").status_code == 401


def test_aluno_ve_so_os_casos_dele(client, cenario):
    resposta = client.get("/api/casos", headers=entrar(client, ALUNO))
    assert resposta.status_code == 200
    assert titulos(resposta) == {"Ação de Alimentos e Guarda", "Indenização por Danos Morais"}
    assert resposta.get_json()["contagens"] == {
        "todos": 2, "em_andamento": 1, "pendente": 0, "encerrado": 1,
    }


def test_aluno_nao_abre_caso_de_outro(client, cenario):
    resposta = client.get(f"/api/casos/{cenario.alheio}", headers=entrar(client, ALUNO))
    assert resposta.status_code == 404


def test_aluno_abre_o_proprio_caso_com_equipe(client, cenario):
    resposta = client.get(f"/api/casos/{cenario.meu}", headers=entrar(client, ALUNO))
    assert resposta.status_code == 200
    caso = resposta.get_json()["caso"]
    assert caso["assistido"]["nome"] == "Maria Assistida"
    assert caso["professor"]["nome"] == "Ana Professora"
    assert [a["nome"] for a in caso["alunos"]] == ["Pedro Aluno"]


def test_assistido_ve_so_os_proprios_casos(client, cenario):
    cabecalho = entrar(client, ASSISTIDO)
    assert len(client.get("/api/casos", headers=cabecalho).get_json()["itens"]) == 2
    assert client.get(f"/api/casos/{cenario.alheio}", headers=cabecalho).status_code == 404


def test_professor_ve_so_os_supervisionados(client, cenario):
    resposta = client.get("/api/casos", headers=entrar(client, PROFESSOR))
    assert resposta.get_json()["total"] == 2  # o caso alheio não tem professor


def test_gestao_ve_todos(client, cenario):
    resposta = client.get("/api/casos", headers=entrar(client, GESTAO))
    assert resposta.get_json()["total"] == 3


def test_filtro_por_situacao_mantem_as_contagens(client, cenario):
    resposta = client.get("/api/casos?situacao=encerrado", headers=entrar(client, ALUNO))
    corpo_ = resposta.get_json()
    assert titulos(resposta) == {"Indenização por Danos Morais"}
    assert corpo_["contagens"]["todos"] == 2


def test_situacao_invalida(client, cenario):
    assert client.get("/api/casos?situacao=xpto", headers=entrar(client, ALUNO)).status_code == 400


def test_busca_por_titulo_numero_e_assistido(client, cenario):
    h = entrar(client, GESTAO)
    assert titulos(client.get("/api/casos?q=alimentos", headers=h)) == {"Ação de Alimentos e Guarda"}
    assert titulos(client.get("/api/casos?q=0999", headers=h)) == {"Pensão por Morte"}
    assert len(client.get("/api/casos?q=Maria", headers=h).get_json()["itens"]) == 2


# --- Atendimentos -----------------------------------------------------------------

def test_aluno_registra_atendimento_e_ele_aparece_na_lista_e_no_historico(client, cenario):
    h = entrar(client, ALUNO)
    resposta = client.post(f"/api/casos/{cenario.meu}/atendimentos", json=corpo(), headers=h)
    assert resposta.status_code == 201
    criado = resposta.get_json()["atendimento"]
    assert criado["registrado_por"] == "Pedro Aluno"
    assert criado["hora_inicio"] == "15:00" and criado["hora_termino"] == "15:40"

    lista = client.get(f"/api/casos/{cenario.meu}/atendimentos", headers=h).get_json()
    assert lista["total"] == 1 and lista["itens"][0]["assunto"] == "Protocolo da petição"

    detalhe = client.get(f"/api/casos/{cenario.meu}/atendimentos/{criado['id']}", headers=h)
    assert detalhe.get_json()["atendimento"]["caso"]["titulo"] == "Ação de Alimentos e Guarda"

    registros = db.session.scalars(
        db.select(Historico).filter_by(caso_id=cenario.meu, acao="atendimento_registrado")
    ).all()
    assert len(registros) == 1


def test_aluno_nao_registra_em_caso_de_outro(client, cenario):
    resposta = client.post(f"/api/casos/{cenario.alheio}/atendimentos", json=corpo(),
                           headers=entrar(client, ALUNO))
    assert resposta.status_code == 404


@pytest.mark.parametrize("credencial", [GESTAO, ASSISTIDO])
def test_so_aluno_e_professor_registram_atendimento(client, cenario, credencial):
    resposta = client.post(f"/api/casos/{cenario.meu}/atendimentos", json=corpo(),
                           headers=entrar(client, credencial))
    assert resposta.status_code == 403


def test_nao_registra_em_caso_encerrado(client, cenario):
    resposta = client.post(f"/api/casos/{cenario.encerrado}/atendimentos", json=corpo(),
                           headers=entrar(client, ALUNO))
    assert resposta.status_code == 409


@pytest.mark.parametrize(
    "extra",
    [
        {"hora_termino": "14:00"},                                   # término antes do início
        {"hora_termino": "15:00"},                                   # término igual ao início
        {"data": (date.today() + timedelta(days=3)).isoformat()},    # data futura
        {"modalidade": "telefone"},
        {"hora_inicio": "25:99"},
        {"assunto": ""},
        {"local": None},
    ],
)
def test_atendimento_com_dados_invalidos(client, cenario, extra):
    resposta = client.post(f"/api/casos/{cenario.meu}/atendimentos", json=corpo(**extra),
                           headers=entrar(client, ALUNO))
    assert resposta.status_code == 400


def test_atendimento_sem_campos_obrigatorios(client, cenario):
    resposta = client.post(f"/api/casos/{cenario.meu}/atendimentos", json={},
                           headers=entrar(client, ALUNO))
    assert resposta.status_code == 400
    assert "assunto" in resposta.get_json()["detalhes"]


def test_filtro_atuais_e_antigos(client, cenario):
    h = entrar(client, ALUNO)
    db.session.add(Atendimento(
        caso_id=cenario.meu, assistido_id=db.session.get(Caso, cenario.meu).assistido_id,
        assunto="Antigo", descricao="Atendimento de dois anos atrás.",
        data_hora=datetime.now() - timedelta(days=800),
    ))
    db.session.commit()
    client.post(f"/api/casos/{cenario.meu}/atendimentos", json=corpo(), headers=h)

    atuais = client.get(f"/api/casos/{cenario.meu}/atendimentos?periodo=atuais", headers=h).get_json()
    antigos = client.get(f"/api/casos/{cenario.meu}/atendimentos?periodo=antigos", headers=h).get_json()
    assert [a["assunto"] for a in atuais["itens"]] == ["Protocolo da petição"]
    assert [a["assunto"] for a in antigos["itens"]] == ["Antigo"]
    assert client.get(f"/api/casos/{cenario.meu}/atendimentos?periodo=x", headers=h).status_code == 400


def test_assistido_consulta_atendimentos_do_proprio_caso(client, cenario):
    client.post(f"/api/casos/{cenario.meu}/atendimentos", json=corpo(), headers=entrar(client, ALUNO))
    h = entrar(client, ASSISTIDO)
    assert client.get(f"/api/casos/{cenario.meu}/atendimentos", headers=h).get_json()["total"] == 1
    assert client.get(f"/api/casos/{cenario.alheio}/atendimentos", headers=h).status_code == 404