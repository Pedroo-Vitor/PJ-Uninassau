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
        # --- Dados de demonstração (dia 6): equipe e assistidos extras ---
    ("Helena Duarte", "helena@sgpj.local", PERFIL_GESTAO, {}),
    ("Roberto Guimarães", "roberto@sgpj.local", PERFIL_PROFESSOR, {"matricula": "P0102", "telefone": "(83) 99355-0102"}),
    ("Camila Rocha", "camila@sgpj.local", PERFIL_PROFESSOR, {"matricula": "P0103", "telefone": "(83) 99355-0103"}),
    ("Paulo Neves", "paulo@sgpj.local", PERFIL_PROFESSOR, {"matricula": "P0104", "telefone": "(83) 99355-0104"}),
    ("Yvina Bellini", "yvina@sgpj.local", PERFIL_ALUNO, {"matricula": "20260104", "periodo": 8, "telefone": "(83) 99561-0104"}),
    ("Beatriz Lima", "beatriz@sgpj.local", PERFIL_ALUNO, {"matricula": "20260105", "periodo": 7, "telefone": "(83) 99561-0105"}),
    ("Rafaela Costa", "rafaela@sgpj.local", PERFIL_ALUNO, {"matricula": "20260106", "periodo": 6, "telefone": "(83) 99561-0106"}),
    ("Thiago Mendes", "thiago@sgpj.local", PERFIL_ALUNO, {"matricula": "20260107", "periodo": 9, "telefone": "(83) 99561-0107"}),
    ("Carla Nogueira", "carla@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "123.456.781-43", "telefone": "(83) 99888-0003", "cidade": "João Pessoa", "uf": "PB"}),
    ("Ana Beatriz Souza", "anabeatriz@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "234.567.892-54", "telefone": "(83) 99888-0004", "cidade": "João Pessoa", "uf": "PB"}),
    ("José Ferreira", "jose@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "345.678.913-09", "telefone": "(83) 99888-0005", "cidade": "Bayeux", "uf": "PB"}),
    ("Francisca Lima", "francisca@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "456.789.124-45", "telefone": "(83) 99888-0006", "cidade": "Santa Rita", "uf": "PB"}),
    ("Antônio Carlos Silva", "antonio@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "567.891.235-63", "telefone": "(83) 99888-0007", "cidade": "João Pessoa", "uf": "PB"}),
    ("Luciana Martins", "luciana@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "678.912.346-63", "telefone": "(83) 99888-0008", "cidade": "Cabedelo", "uf": "PB"}),
    ("Marcos Vinícius Rocha", "marcos@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "789.123.457-45", "telefone": "(83) 99888-0009", "cidade": "João Pessoa", "uf": "PB"}),
    ("Severino Araújo", "severino@sgpj.local", PERFIL_ASSISTIDO,
     {"cpf": "891.234.568-09", "telefone": "(83) 99888-0010", "cidade": "Conde", "uf": "PB"}),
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

# --- Demonstração (dia 6): volume para o painel da gestão ------------------------------
# Datas relativas a hoje, para o painel sempre mostrar números no mês atual.
# numero, titulo, area, situacao, dias desde a abertura, dias desde o encerramento,
# assistido, professor, alunos, descricao, forum
CASOS_DEMO = [
    ("2026.1101-A", "Divórcio Consensual", "Direito de Família", "em_andamento", 200, None,
     "carla@sgpj.local", "roberto@sgpj.local", ["yvina@sgpj.local", "gabriel@sgpj.local"],
     "Divórcio consensual com partilha de bens e definição de visitas.",
     "Vara de Família da Comarca de João Pessoa/PB."),
    ("2026.1102-B", "Investigação de Paternidade", "Direito de Família", "em_andamento", 150, None,
     "anabeatriz@sgpj.local", "roberto@sgpj.local", ["lucas@sgpj.local"],
     "Ação de investigação de paternidade cumulada com alimentos.",
     "Vara de Família da Comarca de João Pessoa/PB."),
    ("2026.1103-C", "Revisão de Benefício do INSS", "Direito Previdenciário", "pendente", 120, None,
     "jose@sgpj.local", "camila@sgpj.local", ["beatriz@sgpj.local"],
     "Revisão do cálculo do benefício por incapacidade.",
     "Juizado Especial Federal de João Pessoa/PB."),
    ("2026.1104-D", "Reclamação Trabalhista - Verbas Rescisórias", "Direito do Trabalho", "em_andamento", 90, None,
     "francisca@sgpj.local", "paulo@sgpj.local", ["thiago@sgpj.local", "rafaela@sgpj.local"],
     "Cobrança de verbas rescisórias não pagas após dispensa sem justa causa.",
     "Vara do Trabalho de Santa Rita/PB."),
    ("2026.1105-E", "Cobrança Indevida em Fatura de Energia", "Direito do Consumidor", "encerrado", 180, 40,
     "antonio@sgpj.local", "camila@sgpj.local", ["gabriel@sgpj.local"],
     "Restituição de valores cobrados em duplicidade na fatura de energia.",
     "Juizado Especial Cível da Comarca de João Pessoa/PB."),
    ("2026.1106-F", "Usucapião de Imóvel Urbano", "Direito Civil", "pendente", 75, None,
     "severino@sgpj.local", "roberto@sgpj.local", ["yvina@sgpj.local"],
     "Regularização da posse de imóvel ocupado há mais de 15 anos.",
     "Vara Cível da Comarca de Conde/PB."),
    ("2026.1107-G", "Alimentos Gravídicos", "Direito de Família", "em_andamento", 20, None,
     "luciana@sgpj.local", "professor@sgpj.local", ["rafaela@sgpj.local"],
     "Pedido de alimentos gravídicos ao suposto pai.",
     "Vara de Família da Comarca de Cabedelo/PB."),
    ("2026.1108-H", "Negativação Indevida no SPC", "Direito do Consumidor", "em_andamento", 6, None,
     "marcos@sgpj.local", "paulo@sgpj.local", ["thiago@sgpj.local"],
     "Exclusão do nome do cadastro de inadimplentes e indenização.",
     "Juizado Especial Cível da Comarca de João Pessoa/PB."),
    ("2026.1109-J", "Inventário Extrajudicial", "Direito Civil", "encerrado", 160, 15,
     "joao@sgpj.local", "professor@sgpj.local", ["beatriz@sgpj.local"],
     "Inventário e partilha em cartório, com herdeiros maiores e capazes.",
     "2º Tabelionato de Notas de João Pessoa/PB."),
    ("2026.1110-K", "Guarda Compartilhada", "Direito de Família", "pendente", 45, None,
     "carla@sgpj.local", "camila@sgpj.local", ["lucas@sgpj.local", "yvina@sgpj.local"],
     "Definição de guarda compartilhada e calendário de convivência.",
     "Vara de Família da Comarca de João Pessoa/PB."),
    ("2026.1111-L", "Aposentadoria por Idade", "Direito Previdenciário", "em_andamento", 2, None,
     "severino@sgpj.local", "camila@sgpj.local", ["beatriz@sgpj.local"],
     "Requerimento de aposentadoria por idade rural.",
     "Juizado Especial Federal de João Pessoa/PB."),
    ("2026.1112-M", "Rescisão de Contrato de Academia", "Direito do Consumidor", "encerrado", 100, 70,
     "assistido@sgpj.local", "paulo@sgpj.local", ["rafaela@sgpj.local"],
     "Cancelamento de contrato com multa abusiva.",
     "Juizado Especial Cível da Comarca de João Pessoa/PB."),
]

# Atendimentos de acompanhamento: número do processo -> [(dias atrás, hora, assunto, modalidade)].
# Registrados em rodízio pelos alunos do caso.
ATENDIMENTOS_DEMO = {
    "2026.1101-A": [(60, 9, "Coleta de documentos do casal", "presencial"),
                    (2, 14, "Revisão do acordo de partilha", "online")],
    "2026.1102-B": [(30, 10, "Orientação sobre o exame de DNA", "presencial"),
                    (1, 15, "Retorno sobre a data do exame", "online")],
    "2026.1103-C": [(40, 9, "Análise da carta de concessão", "presencial")],
    "2026.1104-D": [(50, 10, "Cálculo das verbas rescisórias", "presencial"),
                    (2, 9, "Preparação para a audiência inicial", "online"),
                    (1, 16, "Conferência das testemunhas", "presencial")],
    "2026.1105-E": [(120, 14, "Retorno sobre danos morais", "presencial")],
    "2026.1107-G": [(10, 11, "Orientações sobre alimentos gravídicos", "presencial"),
                    (1, 10, "Juntada dos exames de pré-natal", "online")],
    "2026.1108-H": [(3, 14, "Análise do comprovante de pagamento", "presencial")],
    "2026.1110-K": [(20, 15, "Escuta sobre a rotina da criança", "presencial")],
}

# Atividades: número -> [(título, índice do aluno no caso, prazo em dias a partir de hoje, status)]
ATIVIDADES_DEMO = {
    "2026.1101-A": [("Minuta do acordo de divórcio", 0, 5, "pendente"),
                    ("Planilha de partilha de bens", 1, -3, "entregue")],
    "2026.1102-B": [("Petição de investigação de paternidade", 0, 4, "revisao")],
    "2026.1103-C": [("Cálculo da renda mensal inicial", 0, -2, "pendente")],
    "2026.1104-D": [("Rol de testemunhas", 0, 2, "pendente"),
                    ("Planilha de verbas rescisórias", 1, -10, "validada")],
    "2026.1106-F": [("Levantamento de documentos do imóvel", 0, 12, "pendente")],
    "2026.1107-G": [("Petição de alimentos gravídicos", 0, 6, "pendente")],
    "2026.1108-H": [("Notificação extrajudicial ao credor", 0, 3, "entregue")],
    "2026.1110-K": [("Proposta de calendário de convivência", 1, 9, "pendente")],
}

# Eventos (audiências): número -> [(título, dias a partir de hoje, hora, local)]
EVENTOS_DEMO = {
    "2026.1101-A": [("Audiência de Homologação do Acordo", 4, 9, "Fórum Cível - Sala 105")],
    "2026.1104-D": [("Audiência Inicial Trabalhista", 6, 10, "Vara do Trabalho de Santa Rita")],
    "2026.1102-B": [("Coleta do Exame de DNA", 2, 8, "Laboratório credenciado - Centro")],
    "2026.1106-F": [("Audiência de Justificação de Posse", 20, 14, "Fórum de Conde")],
}

# Atendimentos iniciais ainda sem caso (triagem aguardando decisão da gestão).
TRIAGENS_SEM_CASO = [
    ("francisca@sgpj.local", 1, "Dúvida sobre pensão por morte",
     "Relato do falecimento do companheiro e dúvidas sobre o direito à pensão."),
    ("antonio@sgpj.local", 2, "Problema com contrato de financiamento",
     "Relato de cobrança de juros acima do contratado no financiamento do veículo."),
]


def _em(dias_atras: int, hora: int = 9) -> datetime:
    return datetime.combine(date.today() - timedelta(days=dias_atras), time(hora, 0))


def _historico(caso_id, usuario_id, acao, descricao, quando):
    registrar(caso_id, usuario_id, acao, descricao).criado_em = quando


def seed_demo():
    """Casos em todas as situações, atendimentos, atividades, prazos e histórico. Idempotente."""
    gestao = _por_email("helena@sgpj.local")
    criados = 0
    for (numero, titulo, area, situacao, dias_abertura, dias_encerramento,
         email_assistido, email_prof, emails_alunos, descricao, forum) in CASOS_DEMO:
        if db.session.scalar(db.select(Caso).filter_by(numero_processo=numero)):
            continue
        assistido = _por_email(email_assistido).assistido
        prof = _por_email(email_prof)
        alunos = [_por_email(e) for e in emails_alunos]
        abertura = _em(dias_abertura, 9)

        triagem = Atendimento(
            assistido_id=assistido.id, registrado_por_id=gestao.id,
            assunto="Triagem inicial", data_hora=abertura, hora_termino=time(9, 40),
            modalidade="presencial", local="NPJ UNINASSAU - sala 401",
            participantes=f"{assistido.usuario.nome}, Equipe NPJ",
            descricao=f"Primeiro atendimento: {descricao}",
        )
        db.session.add(triagem)
        db.session.flush()
        caso = Caso(
            numero_processo=numero, titulo=titulo, area=area, descricao=descricao,
            forum_vara=forum, situacao=situacao, data_abertura=abertura.date(),
            data_encerramento=(
                date.today() - timedelta(days=dias_encerramento) if dias_encerramento else None
            ),
            atendimento_id=triagem.id, assistido_id=assistido.id,
            professor_id=prof.professor.id, alunos=[a.aluno for a in alunos],
        )
        db.session.add(caso)
        db.session.flush()
        triagem.caso_id = caso.id

        _historico(caso.id, gestao.id, "caso_aberto", "Caso aberto a partir do atendimento: Triagem inicial", abertura)
        _historico(caso.id, gestao.id, "professor_definido", f"Professor definido: {prof.nome}", abertura)
        for aluno in alunos:
            _historico(caso.id, gestao.id, "aluno_vinculado", f"Aluno vinculado: {aluno.nome}", abertura)

        for i, (dias, hora, assunto, modalidade) in enumerate(ATENDIMENTOS_DEMO.get(numero, [])):
            quem = alunos[i % len(alunos)]
            quando = _em(dias, hora)
            db.session.add(Atendimento(
                caso_id=caso.id, assistido_id=assistido.id, aluno_id=quem.aluno.id,
                registrado_por_id=quem.id, assunto=assunto, data_hora=quando,
                hora_termino=time(hora, 45), modalidade=modalidade,
                local="NPJ UNINASSAU - sala 402" if modalidade == "presencial" else "Google Meet",
                participantes=f"{quem.nome}, {assistido.usuario.nome}",
                descricao=f"{assunto}. Registro feito para acompanhamento do caso.",
            ))
            _historico(caso.id, quem.id, "atendimento_registrado", f"Atendimento registrado: {assunto}", quando)

        for titulo_ativ, indice, dias_prazo, status in ATIVIDADES_DEMO.get(numero, []):
            aluno = alunos[indice]
            prazo = date.today() + timedelta(days=dias_prazo)
            atividade = Atividade(
                caso_id=caso.id, aluno_id=aluno.aluno.id, professor_id=prof.professor.id,
                titulo=titulo_ativ, descricao=f"{titulo_ativ} referente ao caso {titulo}.",
                status=status, prazo=prazo, criada_em=_em(15),
                resposta="Atividade enviada para avaliação." if status != "pendente" else None,
                entregue_em=_em(1) if status in ("entregue", "validada", "revisao") else None,
                validada_em=_em(0, 8) if status == "validada" else None,
            )
            db.session.add(atividade)
            db.session.flush()
            db.session.add(Prazo(
                caso_id=caso.id, atividade_id=atividade.id, descricao=f"Entrega: {titulo_ativ}",
                data=prazo, concluido=status in ("entregue", "validada"),
            ))
            _historico(caso.id, prof.id, "atividade_criada", f"Atividade criada: {titulo_ativ}", _em(15))

        for titulo_ev, dias, hora, local in EVENTOS_DEMO.get(numero, []):
            db.session.add(Prazo(
                caso_id=caso.id, descricao=titulo_ev, data=date.today() + timedelta(days=dias),
                hora=time(hora, 0), local=local,
                observacao="Levar documento oficial com foto.",
            ))

        if situacao != "em_andamento":
            quando = (
                _em(dias_encerramento, 17) if dias_encerramento else _em(max(dias_abertura // 2, 1), 17)
            )
            rotulo = "Encerrado" if situacao == "encerrado" else "Pendente"
            _historico(
                caso.id, prof.id, "situacao_alterada",
                f"Em andamento -> {rotulo}. Motivo: atualização de demonstração.", quando,
            )
        criados += 1

    for email, dias, assunto, descricao in TRIAGENS_SEM_CASO:
        assistido = _por_email(email).assistido
        if db.session.scalar(db.select(Atendimento).filter_by(assistido_id=assistido.id, assunto=assunto)):
            continue
        db.session.add(Atendimento(
            assistido_id=assistido.id, registrado_por_id=gestao.id, assunto=assunto,
            data_hora=_em(dias, 10), hora_termino=time(10, 30), modalidade="presencial",
            local="NPJ UNINASSAU - sala 401", descricao=descricao,
        ))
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
        print(f"{seed_demo()} item(ns) de demonstração criado(s).")