import os
from datetime import date, datetime, time, timedelta

from app import create_app
from app.extensions import db
from app.models.caso import Atendimento, Atividade, Caso, Orientacao, Prazo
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
from app.services.historico import registrar

SENHA_PADRAO = os.getenv("SEED_PASSWORD", "Senha@123")

# nome, e-mail, perfil, dados da linha de perfil (Assistido / Aluno / Professor)
USUARIOS = [
    (
        "Maria Assistida", "assistido@sgpj.local", PERFIL_ASSISTIDO,
        {"cpf": "111.444.777-35", "telefone": "(83) 99999-0001"},
    ),
    ("Pedro Aluno", "aluno@sgpj.local", PERFIL_ALUNO, {"matricula": "20260001", "periodo": 6}),
    ("Ana Professora", "professor@sgpj.local", PERFIL_PROFESSOR, {"matricula": "P0001"}),
    ("Carlos Coordenador", "gestao@sgpj.local", PERFIL_GESTAO, {}),
    ("Lucas Almeida", "lucas@sgpj.local", PERFIL_ALUNO, {"matricula": "20260102", "periodo": 6}),
    ("Gabriel Santos", "gabriel@sgpj.local", PERFIL_ALUNO, {"matricula": "20260103", "periodo": 7}),
    ("João Assistido", "joao@sgpj.local", PERFIL_ASSISTIDO, {"cpf": "390.533.447-05", "telefone": "(83) 99888-0002"}),
]

MODELO_DO_PERFIL = {
    PERFIL_ASSISTIDO: Assistido,
    PERFIL_ALUNO: Aluno,
    PERFIL_PROFESSOR: Professor,
}


def seed_usuarios():
    criados = 0
    for nome, email, perfil, dados_perfil in USUARIOS:
        usuario = db.session.scalar(db.select(Usuario).filter_by(email=email))
        if usuario is None:
            usuario = Usuario(nome=nome, email=email, perfil=perfil, primeiro_acesso=False)
            usuario.set_senha(SENHA_PADRAO)
            db.session.add(usuario)
            db.session.flush()  # gera o id usado na linha de perfil
            criados += 1
        modelo = MODELO_DO_PERFIL.get(perfil)
        if modelo is not None and db.session.scalar(
            db.select(modelo).filter_by(usuario_id=usuario.id)
        ) is None:
            db.session.add(modelo(usuario_id=usuario.id, **dados_perfil))
    db.session.commit()
    return criados

TELEFONES = {  # só preenche se estiver vazio
    "aluno@sgpj.local": "(83) 99561-1331",
    "lucas@sgpj.local": "(83) 99146-1234",
    "professor@sgpj.local": "(83) 99355-5678",
}

CASOS = [
    {
        "numero": "2026.0841-A", "titulo": "Ação de Alimentos e Guarda",
        "area": "Direito de Família", "situacao": "em_andamento",
        "abertura": date(2026, 3, 12),
        "descricao": "Ação de Alimentos e Guarda, envolvendo a definição de pensão alimentícia e questões relacionadas à guarda do filho.",
        "forum": "Vara de Família e Sucessões da Comarca de João Pessoa/PB.",
        "assistido": "assistido@sgpj.local", "professor": "professor@sgpj.local",
        "alunos": ["aluno@sgpj.local", "lucas@sgpj.local"],
        # assunto, início, término, modalidade, local, participantes, descrição, quem registra
        "atendimentos": [
            ("Triagem Inicial e Abertura do Atendimento", datetime(2026, 3, 12, 9, 0), time(9, 40),
             "presencial", "NPJ UNINASSAU - sala 401", "Maria Assistida",
             "Primeira consulta para compreender a situação familiar e identificar as necessidades relacionadas à pensão alimentícia e à guarda do filho.",
             "gestao@sgpj.local"),
            ("Orientação sobre Documentos Necessários", datetime(2026, 3, 20, 14, 30), time(15, 0),
             "presencial", "NPJ UNINASSAU - sala 401", "Pedro Aluno, Maria Assistida",
             "A assistida recebeu orientações sobre os documentos necessários, incluindo documentos pessoais, comprovante de residência e comprovantes de despesas do filho.",
             "aluno@sgpj.local"),
            ("Análise de Documentos e Informações", datetime(2026, 4, 15, 10, 0), time(10, 30),
             "presencial", "NPJ UNINASSAU - sala 402", "Ana Professora, Pedro Aluno",
             "Conferência dos documentos apresentados pela assistida e organização das informações para a petição inicial.",
             "professor@sgpj.local"),
            ("Atendimento de Acompanhamento", datetime(2026, 8, 14, 14, 15), time(14, 45),
             "online", "Google Meet", "Lucas Almeida, Maria Assistida",
             "A assistida entrou em contato para esclarecer dúvidas sobre o andamento do caso. Foram fornecidas informações sobre as etapas realizadas.",
             "lucas@sgpj.local"),
            ("Protocolo da Ação de Alimentos e Guarda", datetime(2026, 10, 20, 15, 0), time(15, 40),
             "online", "Google Meet", "Pedro Aluno, Ana Professora, Maria Assistida",
             "Registrado o protocolo da petição inicial. A documentação foi encaminhada para análise e acompanhamento do andamento processual.",
             "aluno@sgpj.local"),
        ],
    },
    {
        "numero": "2026.0412-D", "titulo": "Ação de Indenização por Danos Morais",
        "area": "Direito do Consumidor", "situacao": "encerrado",
        "abertura": date(2026, 8, 10), "encerramento": date(2026, 11, 5),
        "descricao": "Ação de indenização por danos morais decorrentes de cobrança indevida.",
        "forum": "Juizado Especial Cível da Comarca de João Pessoa/PB.",
        "assistido": "assistido@sgpj.local", "professor": "professor@sgpj.local",
        "alunos": ["aluno@sgpj.local", "gabriel@sgpj.local"],
        "atendimentos": [
            ("Triagem Inicial", datetime(2026, 8, 10, 9, 0), time(9, 30), "presencial",
             "NPJ UNINASSAU - sala 401", "Maria Assistida",
             "Relato da cobrança indevida e levantamento dos documentos.", "gestao@sgpj.local"),
        ],
    },
    {
        "numero": "2026.0577-C", "titulo": "Revisão de Contrato de Aluguel",
        "area": "Direito Civil", "situacao": "pendente",
        "abertura": date(2026, 9, 2),
        "descricao": "Revisão de cláusulas abusivas em contrato de locação residencial.",
        "forum": "Vara Cível da Comarca de João Pessoa/PB.",
        "assistido": "assistido@sgpj.local", "professor": "professor@sgpj.local",
        "alunos": ["aluno@sgpj.local"],
        "atendimentos": [
            ("Triagem Inicial", datetime(2026, 9, 2, 10, 0), time(10, 30), "presencial",
             "NPJ UNINASSAU - sala 402", "Maria Assistida",
             "Análise preliminar do contrato de locação.", "gestao@sgpj.local"),
        ],
    },
    {  # Caso de OUTRO aluno e OUTRA assistida: o aluno@ e a Maria não devem enxergá-lo.
        "numero": "2026.0999-B", "titulo": "Regularização de Pensão por Morte",
        "area": "Direito Previdenciário", "situacao": "em_andamento",
        "abertura": date(2026, 10, 1),
        "descricao": "Requerimento de pensão por morte junto ao INSS.",
        "forum": "Juizado Especial Federal de João Pessoa/PB.",
        "assistido": "joao@sgpj.local", "professor": "professor@sgpj.local",
        "alunos": ["lucas@sgpj.local"],
        "atendimentos": [
            ("Triagem Inicial", datetime(2026, 10, 1, 9, 0), time(9, 30), "presencial",
             "NPJ UNINASSAU - sala 401", "João Assistido",
             "Levantamento de documentos para o requerimento.", "gestao@sgpj.local"),
        ],
    },
]


def _por_email(email):
    return db.session.scalar(db.select(Usuario).filter_by(email=email))


def seed_casos():
    """Casos de desenvolvimento. Idempotente (usa o número do processo como chave)."""
    for email, telefone in TELEFONES.items():
        usuario = _por_email(email)
        linha = usuario and (usuario.aluno or usuario.professor)
        if linha is not None and not linha.telefone:
            linha.telefone = telefone

    criados = 0
    for c in CASOS:
        if db.session.scalar(db.select(Caso).filter_by(numero_processo=c["numero"])):
            continue
        assistido = _por_email(c["assistido"]).assistido
        caso = Caso(
            numero_processo=c["numero"], titulo=c["titulo"], descricao=c["descricao"],
            area=c["area"], forum_vara=c["forum"], situacao=c["situacao"],
            data_abertura=c["abertura"], data_encerramento=c.get("encerramento"),
            assistido_id=assistido.id,
            professor_id=_por_email(c["professor"]).professor.id,
            alunos=[_por_email(e).aluno for e in c["alunos"]],
        )
        db.session.add(caso)
        db.session.flush()

        primeiro = None
        for assunto, inicio, termino, modalidade, local, participantes, descricao, email in c["atendimentos"]:
            quem = _por_email(email)
            atendimento = Atendimento(
                caso_id=caso.id, assistido_id=assistido.id,
                aluno_id=quem.aluno.id if quem.aluno else None,
                registrado_por_id=quem.id, assunto=assunto, data_hora=inicio,
                hora_termino=termino, modalidade=modalidade, local=local,
                participantes=participantes, descricao=descricao,
            )
            db.session.add(atendimento)
            db.session.flush()
            registrar(caso.id, quem.id, "atendimento_registrado", f"Atendimento registrado: {assunto}")
            primeiro = primeiro or atendimento
        caso.atendimento_id = primeiro.id  # o primeiro atendimento é a origem do caso
        criados += 1
    db.session.commit()
    return criados

def seed_acompanhamento():
    """Atividades, prazos, eventos e orientações de desenvolvimento. Idempotente."""
    hoje, agora = date.today(), datetime.now()
    caso = db.session.scalar(db.select(Caso).filter_by(numero_processo="2026.0841-A"))
    encerrado = db.session.scalar(db.select(Caso).filter_by(numero_processo="2026.0412-D"))
    if caso is None or encerrado is None:
        print("Rode seed_casos antes: faltam os casos 2026.0841-A / 2026.0412-D.")
        return 0
    prof = _por_email("professor@sgpj.local")
    criados = 0

    # título, descrição, observação, aluno, prazo, status, resposta, entregue_em
    atividades = [
        ("Elaborar petição inicial",
         "Elaborar a petição inicial com base nas informações do caso, observando os requisitos legais aplicáveis.",
         "Confira o modelo disponibilizado antes de iniciar a redação.",
         "aluno@sgpj.local", hoje + timedelta(days=10), "pendente", None, None),
        ("Preparar relatório do atendimento jurídico",
         "Elaborar um relatório contendo o resumo do atendimento realizado, os fatos relatados e os documentos apresentados.",
         "Organize o relatório por tópicos.",
         "aluno@sgpj.local", hoje - timedelta(days=5), "pendente", None, None),
        ("Organizar documentos do assistido",
         "Organizar e conferir os documentos fornecidos pelo assistido, verificando se estão legíveis.",
         "Documentos conferidos e atividade enviada ao professor para avaliação.",
         "aluno@sgpj.local", hoje + timedelta(days=3), "entregue",
         "Conferi e organizei os documentos pessoais, o comprovante de residência e os comprovantes de despesas.",
         agora - timedelta(hours=3)),
        ("Pesquisar jurisprudência sobre pensão alimentícia",
         "Levantar decisões recentes sobre fixação de pensão alimentícia.",
         None, "lucas@sgpj.local", hoje + timedelta(days=6), "pendente", None, None),
    ]
    for titulo, descricao, obs, email, prazo, status, resposta, entregue_em in atividades:
        if db.session.scalar(db.select(Atividade).filter_by(caso_id=caso.id, titulo=titulo)):
            continue
        atividade = Atividade(
            caso_id=caso.id, aluno_id=_por_email(email).aluno.id, professor_id=prof.professor.id,
            titulo=titulo, descricao=descricao, observacao=obs, prazo=prazo, status=status,
            resposta=resposta, criada_em=agora - timedelta(days=15), entregue_em=entregue_em,
        )
        db.session.add(atividade)
        db.session.flush()
        db.session.add(Prazo(
            caso_id=caso.id, atividade_id=atividade.id, descricao=f"Entrega: {titulo}",
            data=prazo, concluido=status in ("entregue", "validada"),
        ))
        registrar(caso.id, prof.id, "atividade_criada", f"Atividade criada: {titulo}")
        criados += 1

    # eventos avulsos: caso, título, data, hora, local, observação
    eventos = [
        (caso, "Audiência de Conciliação e Medição", hoje + timedelta(days=12), time(14, 0),
         "Fórum Rodolfo Aureliano - Sala 302",
         "Trazer documento oficial com fotos e comprovantes de residência."),
        (encerrado, "Audiência de Conciliação", hoje - timedelta(days=60), time(10, 0),
         "Google Meet", None),
    ]
    for c, titulo, data, hora, local, obs in eventos:
        if db.session.scalar(db.select(Prazo).filter_by(caso_id=c.id, descricao=titulo, atividade_id=None)):
            continue
        db.session.add(Prazo(caso_id=c.id, descricao=titulo, data=data, hora=hora, local=local, observacao=obs))
        criados += 1

    orientacoes = [
        ("Revisar fundamentos legais da petição inicial",
         "Estou reenviando a atividade referente ao caso de Ação de Alimentos e Guarda, pois é necessário "
         "aprofundar a fundamentação jurídica e organizar melhor os argumentos apresentados. Revisem os "
         "dispositivos legais aplicáveis e verifiquem se os pedidos estão devidamente justificados.",
         agora - timedelta(days=3)),
        ("Verifiquem os atendimentos",
         "Pessoal, estou solicitando a revisão do relatório de atendimento, pois algumas informações "
         "importantes precisam ser complementadas. Verifiquem se o histórico está descrito de forma clara.",
         agora - timedelta(days=10)),
    ]
    for titulo, texto, criado_em in orientacoes:
        if db.session.scalar(db.select(Orientacao).filter_by(caso_id=caso.id, titulo=titulo)):
            continue
        db.session.add(Orientacao(
            caso_id=caso.id, professor_id=prof.professor.id, titulo=titulo, texto=texto, criado_em=criado_em,
        ))
        registrar(caso.id, prof.id, "orientacao_registrada", f"Orientação registrada: {titulo}")
        criados += 1

    db.session.commit()
    return criados

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        criados = seed_usuarios()
        print(f"{criados} usuário(s) criado(s). Senha padrão: {SENHA_PADRAO}")
        for _, email, perfil, _dados in USUARIOS:
            print(f"  {perfil:<10} {email}")
        print(f"{seed_casos()} caso(s) criado(s).")
        print(f"{seed_acompanhamento()} item(ns) de acompanhamento criado(s).")