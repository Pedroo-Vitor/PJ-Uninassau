"""Cenário com três casos isolados, usado nos testes de permissão, painel e filtros.

Caso A: Maria (assistida), Ana (professora), Pedro (aluno). Em andamento, aberto há 5 dias.
Caso B: João (assistido), Bruno (professor), Lucas (aluno). Pendente, aberto há 40 dias.
Caso C: João, Ana, Lucas e Pedro. Encerrado, aberto há 90 dias.
"""
from datetime import date, datetime, time, timedelta
from types import SimpleNamespace

from app.extensions import db
from app.models.caso import Atendimento, Atividade, Caso, Prazo
from app.models.usuario import Aluno, Assistido, Professor, Usuario

SENHA = "Senha@123"  # a mesma da fixture "usuarios" (conftest.py)
ALUNO = ("20260001", "aluno")            # Pedro
LUCAS = ("20260002", "aluno")
PROFESSOR = ("P0001", "professor")       # Ana
BRUNO = ("P0002", "professor")
GESTAO = ("gestao@sgpj.local", "gestao")
ASSISTIDO = ("111.444.777-35", "assistido")  # Maria
JOAO = ("390.533.447-05", "assistido")


def entrar(client, credencial):
    identificador, perfil = credencial
    resposta = client.post(
        "/api/auth/login",
        json={"identificador": identificador, "senha": SENHA, "perfil": perfil},
    )
    assert resposta.status_code == 200, resposta.get_json()
    return {"Authorization": f"Bearer {resposta.get_json()['access_token']}"}


def _usuario(nome, email, perfil):
    usuario = Usuario(nome=nome, email=email, perfil=perfil, primeiro_acesso=False)
    usuario.set_senha(SENHA)
    db.session.add(usuario)
    db.session.flush()
    return usuario


def _em(dias_atras, hora=10):
    return datetime.combine(date.today() - timedelta(days=dias_atras), time(hora, 0))


def montar_cenario(usuarios):
    hoje = date.today()
    gestao = usuarios["gestao"]
    maria = usuarios["assistido"].assistido
    pedro = usuarios["aluno"].aluno
    ana = usuarios["professor"].professor
    joao = Assistido(usuario_id=_usuario("João Assistido", "joao@sgpj.local", "assistido").id,
                     cpf="390.533.447-05")
    lucas = Aluno(usuario_id=_usuario("Lucas Almeida", "lucas@sgpj.local", "aluno").id,
                  matricula="20260002", periodo=6)
    bruno = Professor(usuario_id=_usuario("Bruno Professor", "bruno@sgpj.local", "professor").id,
                      matricula="P0002")
    db.session.add_all([joao, lucas, bruno])
    db.session.flush()

    caso_a = Caso(numero_processo="2026.9001-A", titulo="Ação de Alimentos", area="Direito de Família",
                  situacao="em_andamento", data_abertura=hoje - timedelta(days=5),
                  assistido_id=maria.id, professor_id=ana.id, alunos=[pedro])
    caso_b = Caso(numero_processo="2026.9002-B", titulo="Revisão de Contrato", area="Direito Civil",
                  situacao="pendente", data_abertura=hoje - timedelta(days=40),
                  assistido_id=joao.id, professor_id=bruno.id, alunos=[lucas])
    caso_c = Caso(numero_processo="2026.9003-C", titulo="Danos Morais", area="Direito do Consumidor",
                  situacao="encerrado", data_abertura=hoje - timedelta(days=90),
                  data_encerramento=hoje - timedelta(days=10),
                  assistido_id=joao.id, professor_id=ana.id, alunos=[lucas, pedro])
    db.session.add_all([caso_a, caso_b, caso_c])
    db.session.flush()

    def atendimento(caso, assistido, dias_atras, aluno=None, quem=None):
        return Atendimento(
            caso_id=caso.id if caso else None, assistido_id=assistido.id,
            aluno_id=aluno.id if aluno else None, registrado_por_id=quem.id,
            assunto="Atendimento de teste", descricao="Descrição do atendimento de teste.",
            data_hora=_em(dias_atras), hora_termino=time(10, 30),
            modalidade="presencial", local="Sala 401",
        )

    db.session.add_all([
        atendimento(caso_a, maria, 5, quem=gestao),                       # triagem do caso A
        atendimento(caso_a, maria, 1, aluno=pedro, quem=usuarios["aluno"]),
        atendimento(caso_b, joao, 30, aluno=lucas, quem=lucas.usuario),
        atendimento(caso_c, joao, 80, aluno=lucas, quem=lucas.usuario),
        atendimento(None, maria, 2, quem=gestao),                         # triagem sem caso
    ])

    db.session.add_all([
        Atividade(caso_id=caso_a.id, aluno_id=pedro.id, professor_id=ana.id,
                  titulo="Petição inicial", status="pendente", prazo=hoje + timedelta(days=5)),
        Atividade(caso_id=caso_a.id, aluno_id=pedro.id, professor_id=ana.id,
                  titulo="Relatório", status="entregue", prazo=hoje + timedelta(days=1)),
        Atividade(caso_id=caso_b.id, aluno_id=lucas.id, professor_id=bruno.id,
                  titulo="Revisar cláusulas", status="revisao", prazo=hoje + timedelta(days=2)),
        # Caso encerrado: não entra nas pendências do painel.
        Atividade(caso_id=caso_c.id, aluno_id=lucas.id, professor_id=ana.id,
                  titulo="Arquivar documentos", status="pendente", prazo=hoje + timedelta(days=2)),
    ])

    db.session.add_all([
        Prazo(caso_id=caso_a.id, descricao="Audiência", data=hoje + timedelta(days=3)),       # conta
        Prazo(caso_id=caso_a.id, descricao="Entrega", data=hoje + timedelta(days=1),
              concluido=True),                                                                 # concluído
        Prazo(caso_id=caso_b.id, descricao="Perícia", data=hoje + timedelta(days=10)),        # fora dos 7 dias
        Prazo(caso_id=caso_c.id, descricao="Retorno", data=hoje + timedelta(days=2)),         # caso encerrado
    ])
    db.session.commit()

    return SimpleNamespace(
        a=caso_a.id, b=caso_b.id, c=caso_c.id,
        maria=maria.id, joao=joao.id, pedro=pedro.id, lucas=lucas.id, ana=ana.id, bruno=bruno.id,
    )