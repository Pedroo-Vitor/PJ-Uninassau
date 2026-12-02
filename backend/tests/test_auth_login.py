import pytest

from app.extensions import db

SENHA = "Senha@123"  # mesma senha criada pela fixture "usuarios" no conftest.py
URL = "/api/auth/login"


def entrar(client, identificador, senha=SENHA, perfil=None):
    corpo = {"identificador": identificador, "senha": senha}
    if perfil is not None:
        corpo["perfil"] = perfil
    return client.post(URL, json=corpo)


@pytest.mark.parametrize(
    "identificador, perfil",
    [
        ("111.444.777-35", "assistido"),  # CPF formatado
        ("11144477735", "assistido"),     # CPF só com dígitos
        ("111444777-35", "assistido"),    # pontuação parcial: só os dígitos contam
        ("20260001", "aluno"),            # matrícula do aluno
        ("P0001", "professor"),           # matrícula do professor
        ("gestao@sgpj.local", "gestao"),  # Gestão não tem matrícula: entra por e-mail
    ],
)
def test_login_com_credenciais_certas(client, usuarios, identificador, perfil):
    resposta = entrar(client, identificador, perfil=perfil)
    assert resposta.status_code == 200
    corpo = resposta.get_json()
    assert corpo["usuario"]["perfil"] == perfil
    assert corpo["access_token"]


def test_token_do_login_acessa_auth_me(client, usuarios):
    token = entrar(client, "20260001", perfil="aluno").get_json()["access_token"]
    resposta = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert resposta.status_code == 200
    assert resposta.get_json()["usuario"]["email"] == "aluno@sgpj.local"


def test_login_sem_perfil_continua_funcionando(client, usuarios):
    assert entrar(client, "20260001").status_code == 200


def test_apelido_antigo_email_ainda_funciona(client, usuarios):
    resposta = client.post(URL, json={"email": "aluno@sgpj.local", "senha": SENHA})
    assert resposta.status_code == 200


def test_senha_errada(client, usuarios):
    resposta = entrar(client, "20260001", senha="errada123", perfil="aluno")
    assert resposta.status_code == 401
    assert "inválidos" in resposta.get_json()["erro"]


def test_identificador_inexistente_tem_a_mesma_resposta_da_senha_errada(client, usuarios):
    inexistente = entrar(client, "99999999", perfil="aluno")
    senha_errada = entrar(client, "20260001", senha="errada123", perfil="aluno")
    assert inexistente.status_code == senha_errada.status_code == 401
    assert inexistente.get_json() == senha_errada.get_json()


def test_perfil_selecionado_diferente_do_cadastro(client, usuarios):
    resposta = entrar(client, "20260001", perfil="professor")  # matrícula é de aluno
    assert resposta.status_code == 403
    assert "perfil" in resposta.get_json()["erro"].lower()


def test_cpf_de_assistido_com_perfil_aluno_e_recusado(client, usuarios):
    assert entrar(client, "111.444.777-35", perfil="aluno").status_code == 403


def test_perfil_errado_com_senha_errada_nao_revela_o_perfil(client, usuarios):
    resposta = entrar(client, "20260001", senha="errada123", perfil="professor")
    assert resposta.status_code == 401


def test_conta_inativa(client, usuarios):
    usuarios["aluno"].ativo = False
    db.session.commit()
    resposta = entrar(client, "20260001", perfil="aluno")
    assert resposta.status_code == 403
    assert "desativada" in resposta.get_json()["erro"]


@pytest.mark.parametrize(
    "corpo",
    [
        {},
        {"identificador": "20260001"},
        {"senha": SENHA},
        {"identificador": "   ", "senha": SENHA},
        {"identificador": 123, "senha": SENHA},
        {"identificador": "20260001", "senha": SENHA, "perfil": "diretor"},
    ],
)
def test_corpo_invalido(client, usuarios, corpo):
    assert client.post(URL, json=corpo).status_code == 400


def test_corpo_que_nao_e_json(client, usuarios):
    assert client.post(URL, data="texto puro").status_code == 400

def test_login_do_assistido_devolve_cpf_mascarado(client, usuarios):
    corpo = entrar(client, "111.444.777-35", perfil="assistido").get_json()
    assert corpo["usuario"]["cpf_mascarado"] == "111.***.***-35"
    assert "111.444.777-35" not in str(corpo)