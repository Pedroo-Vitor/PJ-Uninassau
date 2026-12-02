import io
import os
from types import SimpleNamespace

import pytest

from app.extensions import db
from app.models.caso import Caso, Historico
from app.models.usuario import Aluno, Assistido, Usuario

SENHA = "Senha@123"  # a mesma criada pela fixture "usuarios"
ALUNO = ("20260001", "aluno")          # Pedro
LUCAS = ("20260002", "aluno")
PROFESSOR = ("P0001", "professor")
GESTAO = ("gestao@sgpj.local", "gestao")
ASSISTIDO = ("111.444.777-35", "assistido")  # Maria
JOAO = ("529.982.247-25", "assistido")

PDF = b"%PDF-1.4\n% conteudo de teste\n"
PNG = b"\x89PNG\r\n\x1a\n" + b"0" * 32


def entrar(client, credencial):
    identificador, perfil = credencial
    resposta = client.post(
        "/api/auth/login",
        json={"identificador": identificador, "senha": SENHA, "perfil": perfil},
    )
    return {"Authorization": f"Bearer {resposta.get_json()['access_token']}"}


@pytest.fixture(autouse=True)
def pasta_uploads(app, tmp_path):
    """Cada teste grava numa pasta temporária, nunca em backend/uploads."""
    app.config["UPLOAD_FOLDER"] = str(tmp_path)
    return tmp_path


@pytest.fixture
def cenario(usuarios):
    """Caso da Maria (Pedro + Ana), um caso encerrado dela e um caso alheio (João + Lucas)."""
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


def enviar(client, caso_id, credencial, nome="RG.pdf", conteudo=PDF):
    return client.post(
        f"/api/casos/{caso_id}/documentos",
        data={"arquivo": (io.BytesIO(conteudo), nome)},
        headers=entrar(client, credencial),
        content_type="multipart/form-data",
    )


# --- Anexar e listar -----------------------------------------------------------------

def test_aluno_anexa_e_assistido_do_caso_ve_na_lista(client, cenario):
    resposta = enviar(client, cenario.meu, ALUNO, nome="Petição inicial.pdf")
    assert resposta.status_code == 201
    doc = resposta.get_json()["documento"]
    assert doc["nome"] == "Petição inicial.pdf"
    assert doc["tamanho"] == len(PDF)
    assert doc["enviado_por"] == "Pedro Aluno"
    assert "caminho" not in doc  # o caminho em disco não vaza pela API

    lista = client.get(f"/api/casos/{cenario.meu}/documentos", headers=entrar(client, ASSISTIDO))
    assert lista.status_code == 200
    assert [d["nome"] for d in lista.get_json()["itens"]] == ["Petição inicial.pdf"]


def test_status_inicial_depende_de_quem_anexa(client, cenario):
    do_assistido = enviar(client, cenario.meu, ASSISTIDO, nome="RG.png", conteudo=PNG)
    do_aluno = enviar(client, cenario.meu, ALUNO, nome="Petição.pdf")
    assert do_assistido.get_json()["documento"]["status"] == "em_analise"
    assert do_aluno.get_json()["documento"]["status"] == "validado"


def test_anexar_grava_no_historico(client, cenario):
    enviar(client, cenario.meu, ALUNO)
    registros = db.session.scalars(
        db.select(Historico).filter_by(caso_id=cenario.meu, acao="documento_anexado")
    ).all()
    assert len(registros) == 1


@pytest.mark.parametrize("credencial", [PROFESSOR, GESTAO])
def test_professor_e_gestao_consultam_mas_nao_anexam(client, cenario, credencial):
    assert enviar(client, cenario.meu, credencial).status_code == 403
    enviar(client, cenario.meu, ALUNO)
    assert client.get(f"/api/casos/{cenario.meu}/documentos",
                      headers=entrar(client, credencial)).get_json()["total"] == 1


def test_nao_anexa_em_caso_encerrado(client, cenario):
    assert enviar(client, cenario.encerrado, ALUNO).status_code == 409


def test_listar_exige_login(client, cenario):
    assert client.get(f"/api/casos/{cenario.meu}/documentos").status_code == 401


# --- Validação do arquivo --------------------------------------------------------------

def test_extensao_nao_permitida(client, cenario, pasta_uploads):
    resposta = enviar(client, cenario.meu, ALUNO, nome="virus.exe", conteudo=b"MZ" + b"0" * 20)
    assert resposta.status_code == 400
    assert "arquivo" in resposta.get_json()["detalhes"]
    assert os.listdir(pasta_uploads) == []  # nada foi gravado


def test_conteudo_nao_confere_com_a_extensao(client, cenario, pasta_uploads):
    resposta = enviar(client, cenario.meu, ALUNO, nome="falso.pdf", conteudo=b"isto nao e um pdf")
    assert resposta.status_code == 400
    assert os.listdir(pasta_uploads) == []


def test_arquivo_vazio(client, cenario):
    assert enviar(client, cenario.meu, ALUNO, conteudo=b"").status_code == 400


def test_requisicao_sem_arquivo(client, cenario):
    resposta = client.post(f"/api/casos/{cenario.meu}/documentos", data={},
                           headers=entrar(client, ALUNO), content_type="multipart/form-data")
    assert resposta.status_code == 400
    assert "arquivo" in resposta.get_json()["detalhes"]


def test_arquivo_acima_do_limite(client, app, cenario):
    app.config["MAX_CONTENT_LENGTH"] = 1024
    resposta = enviar(client, cenario.meu, ALUNO, conteudo=PDF + b"x" * 4096)
    assert resposta.status_code == 413


# --- Download -------------------------------------------------------------------------

def test_download_devolve_o_mesmo_conteudo(client, cenario):
    doc = enviar(client, cenario.meu, ALUNO, nome="Certidão nascimento.pdf").get_json()["documento"]
    resposta = client.get(f"/api/casos/{cenario.meu}/documentos/{doc['id']}/download",
                          headers=entrar(client, ASSISTIDO))
    assert resposta.status_code == 200
    assert resposta.data == PDF
    assert resposta.mimetype == "application/pdf"
    assert "attachment" in resposta.headers["Content-Disposition"]


# --- Visibilidade (RN-03 e RN-07) ---------------------------------------------------------

def test_assistido_nao_ve_documentos_de_caso_de_outro(client, cenario):
    enviar(client, cenario.alheio, LUCAS)
    maria = entrar(client, ASSISTIDO)
    assert client.get(f"/api/casos/{cenario.alheio}/documentos", headers=maria).status_code == 404
    assert client.get(f"/api/casos/{cenario.meu}/documentos", headers=entrar(client, JOAO)).status_code == 404


def test_assistido_nao_baixa_documento_de_outro_caso(client, cenario):
    doc = enviar(client, cenario.alheio, LUCAS).get_json()["documento"]
    for credencial in (ASSISTIDO, ALUNO):
        h = entrar(client, credencial)
        # pelo caso alheio
        assert client.get(f"/api/casos/{cenario.alheio}/documentos/{doc['id']}/download",
                          headers=h).status_code == 404
        # usando um caso seu na URL com o id do documento alheio
        assert client.get(f"/api/casos/{cenario.meu}/documentos/{doc['id']}/download",
                          headers=h).status_code == 404


def test_assistido_nao_anexa_em_caso_de_outro(client, cenario):
    assert enviar(client, cenario.alheio, ASSISTIDO).status_code == 404


# --- Remoção --------------------------------------------------------------------------

def test_autor_remove_documento_em_analise(client, cenario, pasta_uploads):
    doc = enviar(client, cenario.meu, ASSISTIDO).get_json()["documento"]
    assert doc["pode_remover"] is True
    h = entrar(client, ASSISTIDO)
    assert client.delete(f"/api/casos/{cenario.meu}/documentos/{doc['id']}", headers=h).status_code == 200
    assert client.get(f"/api/casos/{cenario.meu}/documentos", headers=h).get_json()["total"] == 0
    assert os.listdir(pasta_uploads) == []  # o arquivo também saiu do disco


def test_outro_usuario_nao_remove_documento_do_assistido(client, cenario):
    doc = enviar(client, cenario.meu, ASSISTIDO).get_json()["documento"]
    resposta = client.delete(f"/api/casos/{cenario.meu}/documentos/{doc['id']}",
                             headers=entrar(client, ALUNO))
    assert resposta.status_code == 403


def test_documento_validado_nao_pode_ser_removido(client, cenario):
    doc = enviar(client, cenario.meu, ALUNO).get_json()["documento"]  # nasce validado
    assert doc["pode_remover"] is False
    resposta = client.delete(f"/api/casos/{cenario.meu}/documentos/{doc['id']}",
                             headers=entrar(client, ALUNO))
    assert resposta.status_code == 403