# SGPJ — Sistema de Gestão da Prática Jurídica (UNINASSAU)

MVP desenvolvido para a disciplina **Estágio Supervisionado 1** (Ciência da Computação — UNINASSAU João Pessoa).

| Camada | Tecnologia |
| --- | --- |
| Frontend | React 19 + Vite + Material UI + TanStack Query + Axios |
| Backend | Python + Flask 3, SQLAlchemy, Flask-Migrate (Alembic), Flask-JWT-Extended, Marshmallow |
| Banco de dados | MySQL 8 |
| Testes | pytest (testes de API no próprio MySQL, banco `sgpj_test`) |
| Infraestrutura | Docker Compose (MySQL + backend + frontend) |

---

## 1. Proposta do MVP

A Prática Jurídica (NPJ) é o ambiente acadêmico em que estudantes de Direito atendem pessoas da comunidade e acompanham as demandas delas sob a supervisão de professores. Hoje essas informações ficam espalhadas em papéis, planilhas e mensagens, o que dificulta saber **quem está cuidando de qual caso, quais atividades estão pendentes e quais prazos estão próximos**.

O SGPJ centraliza essas informações em um só lugar, com duas perspectivas complementares:

- **Jurídica:** assistidos, atendimentos, casos, documentos, eventos e prazos.
- **Acadêmica:** atividades atribuídas pelos professores, entregas dos alunos, correções e orientações.

O MVP demonstra o fluxo completo pedido no enunciado:

```mermaid
flowchart LR
    A[Cadastro do assistido] --> B[Atendimento inicial]
    B --> C[Abertura do caso]
    C --> D[Vínculo de professor e alunos]
    D --> E[Atividades e orientações]
    E --> F[Acompanhamento: atendimentos, eventos, documentos]
    F --> G[Encerramento do caso]
```

### Perfis de acesso

| Perfil | O que faz no sistema |
| --- | --- |
| **Gestão / Coordenação** | Cadastra assistidos, alunos e professores; registra o atendimento inicial; abre casos; vincula professor e alunos; acompanha o painel com indicadores; altera a situação e reabre casos. |
| **Professor / Orientador** | Vê apenas os casos que supervisiona; cria atividades; registra orientações e atendimentos; valida ou devolve atividades para revisão; altera a situação do caso. |
| **Aluno / Estagiário** | Vê apenas os casos aos quais está vinculado; registra atendimentos; entrega atividades; lê orientações; anexa documentos. |
| **Assistido (Pessoa atendida)** | Acompanha os próprios casos: visão geral, eventos, atendimentos e documentos. |

### Entidades do domínio (banco de dados)

| Entidade | Papel |
| --- | --- |
| `usuario` | Conta de acesso (nome, e-mail, senha com hash, perfil, ativo). |
| `assistido` / `aluno` / `professor` | Dados específicos de cada perfil (CPF, matrícula, período, telefone...). |
| `atendimento` | Registro de cada atendimento (assunto, data, horário, modalidade, local, participantes). O primeiro dá origem ao caso. |
| `caso` | Demanda jurídica (título, área, nº do processo, fórum/vara, situação: em andamento / pendente / encerrado). |
| `atividade` | Tarefa do professor para um aluno (status: pendente → entregue → validada ou revisão). |
| `prazo` | Eventos e prazos do caso (audiências e entregas de atividades). |
| `orientacao` | Orientação do professor para os alunos do caso. |
| `documento` | Arquivos anexados ao caso (PDF, imagens, DOC/DOCX). |
| `historico` | Trilha de auditoria: quem fez o quê e quando. |

---

## 2. Contas de teste

Todas as contas abaixo são criadas pelo `seed.py`. **Senha padrão: `Senha@123`** (ou o valor de `SEED_PASSWORD`). O login é feito com **matrícula, CPF ou e-mail** e exige escolher o **perfil** correto na tela de login.

Quem é cadastrado pela tela da gestão recebe uma **senha provisória aleatória**, mostrada uma única vez na tela de confirmação. Anote-a.

### Gestão (no login: "Gestão")

| Nome | Login | E-mail | Senha |
| --- | --- | --- | --- |
| Carlos Coordenador | `gestao@sgpj.local` | gestao@sgpj.local | Senha@123 |
| Helena Duarte | `helena@sgpj.local` | helena@sgpj.local | Senha@123 |

### Professores (no login: "Professor")

| Nome | Login (matrícula) | E-mail | Telefone | Senha |
| --- | --- | --- | --- | --- |
| Ana Professora | `P0001` | professor@sgpj.local | (83) 99355-5678 | Senha@123 |
| Roberto Guimarães | `P0102` | roberto@sgpj.local | (83) 99355-0102 | Senha@123 |
| Camila Rocha | `P0103` | camila@sgpj.local | (83) 99355-0103 | Senha@123 |
| Paulo Neves | `P0104` | paulo@sgpj.local | (83) 99355-0104 | Senha@123 |

### Alunos (no login: "Aluno")

| Nome | Login (matrícula) | E-mail | Período | Telefone | Senha |
| --- | --- | --- | --- | --- | --- |
| Pedro Aluno | `20260001` | aluno@sgpj.local | 6º | (83) 99561-1331 | Senha@123 |
| Lucas Almeida | `20260102` | lucas@sgpj.local | 6º | (83) 99146-1234 | Senha@123 |
| Gabriel Santos | `20260103` | gabriel@sgpj.local | 7º | — | Senha@123 |
| Yvina Bellini | `20260104` | yvina@sgpj.local | 8º | (83) 99561-0104 | Senha@123 |
| Beatriz Lima | `20260105` | beatriz@sgpj.local | 7º | (83) 99561-0105 | Senha@123 |
| Rafaela Costa | `20260106` | rafaela@sgpj.local | 6º | (83) 99561-0106 | Senha@123 |
| Thiago Mendes | `20260107` | thiago@sgpj.local | 9º | (83) 99561-0107 | Senha@123 |

### Assistidos (no login: "Pessoa atendida")

| Nome | Login (CPF) | E-mail | Telefone | Cidade | Senha |
| --- | --- | --- | --- | --- | --- |
| Maria Assistida | `111.444.777-35` | assistido@sgpj.local | (83) 99999-0001 | — | Senha@123 |
| João Assistido | `390.533.447-05` | joao@sgpj.local | (83) 99888-0002 | — | Senha@123 |
| Carla Nogueira | `123.456.781-43` | carla@sgpj.local | (83) 99888-0003 | João Pessoa/PB | Senha@123 |
| Ana Beatriz Souza | `234.567.892-54` | anabeatriz@sgpj.local | (83) 99888-0004 | João Pessoa/PB | Senha@123 |
| José Ferreira | `345.678.913-09` | jose@sgpj.local | (83) 99888-0005 | Bayeux/PB | Senha@123 |
| Francisca Lima | `456.789.124-45` | francisca@sgpj.local | (83) 99888-0006 | Santa Rita/PB | Senha@123 |
| Antônio Carlos Silva | `567.891.235-63` | antonio@sgpj.local | (83) 99888-0007 | João Pessoa/PB | Senha@123 |
| Luciana Martins | `678.912.346-63` | luciana@sgpj.local | (83) 99888-0008 | Cabedelo/PB | Senha@123 |
| Marcos Vinícius Rocha | `789.123.457-45` | marcos@sgpj.local | (83) 99888-0009 | João Pessoa/PB | Senha@123 |
| Severino Araújo | `891.234.568-09` | severino@sgpj.local | (83) 99888-0010 | Conde/PB | Senha@123 |

> O CPF pode ser digitado com ou sem pontuação.

### Dados de demonstração já carregados pelo seed

- **16 casos** em todas as situações (em andamento, pendente e encerrado), em 6 áreas do Direito.
- Caso principal: **2026.0841-A — Ação de Alimentos e Guarda** (Maria Assistida, professora Ana, alunos Pedro e Lucas), com 5 atendimentos, 4 atividades, eventos e orientações.
- Atividades em todos os estados (pendente, fora do prazo, entregue, validada, revisão).
- Eventos (audiências) nos próximos dias e 2 atendimentos de triagem ainda **sem caso aberto**.
- As datas do seed são relativas ao dia em que ele roda, então o painel sempre mostra números do mês atual.

---

## 3. Como executar

### Pré-requisitos

- Docker Desktop
- Python 3.12+ (para rodar o backend fora do Docker)
- Node.js 20+ (para rodar o frontend fora do Docker)

Escolha **uma** das opções abaixo. As duas usam a porta 5000 (API) e 5173 (frontend), então não rode as duas ao mesmo tempo.

### Opção A: tudo no Docker (mais simples)

Na raiz do repositório:

```powershell
docker compose up -d --build
```

O backend aplica as migrações, roda o seed e sobe a API automaticamente.

| Serviço | Endereço |
| --- | --- |
| Frontend | http://localhost:5173 |
| API | http://localhost:5000/api/health |
| MySQL | `localhost:3307` (usuário `sgpj`, senha `sgpj`, banco `sgpj`) |

Comandos úteis:

```powershell
docker compose ps                  # situação dos containers
docker compose logs -f backend     # acompanha o log da API
docker compose down                # para tudo (mantém os dados)
docker compose down -v             # para tudo e APAGA o banco (o seed recria na próxima subida)
```

### Opção B: MySQL no Docker, backend e frontend locais (desenvolvimento)

**1. Banco de dados (MySQL no Docker):**

```powershell
docker compose up -d mysql
```

**2. Backend (Flask):** crie o arquivo `backend/.env` pelo editor (não pelo PowerShell) com:

```env
DATABASE_URL=mysql+pymysql://sgpj:sgpj@localhost:3307/sgpj
JWT_SECRET_KEY=troque-por-uma-chave-longa-de-pelo-menos-32-caracteres
CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

```powershell
cd backend
python -m venv venv                  # só na primeira vez
venv\Scripts\Activate.ps1
pip install -r requirements.txt      # só na primeira vez
flask --app run db upgrade           # aplica as migrações
python seed.py                       # cria contas e dados de demonstração (pode rodar de novo, é idempotente)
flask --app run run --debug          # API em http://127.0.0.1:5000
```

**3. Frontend (React + Vite)**, em outro terminal:

```powershell
cd frontend
npm install                          # só na primeira vez
npm run dev                          # http://localhost:5173
```

O Vite repassa as chamadas de `/api` para `http://127.0.0.1:5000`.

**Verificação rápida da API:**

```powershell
Invoke-RestMethod http://127.0.0.1:5000/api/health

$login = Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/api/auth/login `
  -ContentType "application/json" `
  -Body '{"identificador":"gestao@sgpj.local","senha":"Senha@123","perfil":"gestao"}'
$login.usuario
```

Resultado esperado: o `health` responde sem erro e o login devolve o usuário **Carlos Coordenador** com perfil `gestao`.

### Testes automatizados (backend)

Os testes rodam no MySQL, em um banco separado que termina em `_test` (as tabelas dele são apagadas e recriadas a cada execução). Na primeira vez, crie o banco com o usuário root do container:

```powershell
docker exec -it sgpj-mysql mysql -uroot -proot -e "CREATE DATABASE IF NOT EXISTS sgpj_test CHARACTER SET utf8mb4; GRANT ALL ON sgpj_test.* TO 'sgpj'@'%';"
```

Depois:

```powershell
cd backend
venv\Scripts\Activate.ps1
pytest -q
```

Cobrem: login, fluxo do caso, atividades, documentos, painel da gestão, filtros e a matriz de permissões por perfil.

---

## 4. Roteiro de demonstração (um teste por tela)

O roteiro abaixo conta **uma história completa** com um assistido novo. Faça os passos na ordem: cada um usa o que o anterior criou.

> **Dica:** se você ensaiar antes da apresentação, o CPF e o e-mail do passo 1 já estarão cadastrados. Rode `docker compose down -v` e `docker compose up -d` para começar do zero, ou use outro CPF válido: `714.287.938-60` ou `123.456.789-09` (e outro e-mail).

### 1. Cadastrar assistido (Gestão)

Login: **Gestão** → `gestao@sgpj.local` / `Senha@123`

Caminho: Tela inicial → **Cadastros** → aba **Assistidos** → **+ Cadastrar assistido**

| Campo | Valor de teste |
| --- | --- |
| Nome completo | Joana Pereira da Silva |
| CPF | 529.982.247-25 |
| Data de nascimento | 14/05/1990 |
| Telefone | (83) 98877-6655 |
| E-mail | joana.silva@email.com |
| Endereço | Rua das Trincheiras, 120, Centro |
| Cidade / UF | João Pessoa / PB |
| Observações | Mãe solo, dois filhos menores. Prefere contato por WhatsApp. |

Toque em **Cadastrar**.
**Resultado esperado:** tela "Assistido cadastrado" com a **senha provisória** (anote, ela é usada no passo 12).
**Teste negativo:** CPF `111.111.111-11` → "CPF inválido."

### 2. Criar caso + registrar o atendimento inicial (Gestão)

Na tela de confirmação, toque em **Registrar atendimento inicial** (o assistido já vem selecionado). Ou: Tela inicial → **+ Registrar atendimento inicial** e busque "Joana".

| Campo | Valor de teste |
| --- | --- |
| Assunto do atendimento | Pensão alimentícia para os filhos |
| Descrição | A assistida relata que o pai das crianças não contribui com as despesas desde março. Trouxe certidões de nascimento e comprovantes de gastos escolares. |
| Data | hoje |
| Horário | Início 09:00 / Término 09:40 |
| Modalidade | Presencial |
| Local | NPJ UNINASSAU - sala 401 |
| Abrir caso a partir deste atendimento? | **Sim, abrir caso agora** |
| Nome do caso | Ação de Alimentos |
| Área jurídica | Direito de Família |
| Ação / Objeto | Fixação de pensão alimentícia para dois filhos menores. |
| Nº do processo | (deixe em branco) |
| Fórum / Vara | Vara de Família da Comarca de João Pessoa/PB |

Toque em **Registrar**.
**Resultado esperado:** o sistema abre direto a tela **Vincular ao caso**.
**Teste negativo:** término 09:00 com início 09:40 → "O término deve ser depois do início."

### 3. Vincular professor e alunos ao caso (Gestão)

Tela **Vincular ao caso** (ou: **Casos** → caso → **Gerenciar vínculos do caso**).

1. **Adicionar aluno +** → marque **Pedro Aluno** e **Yvina Bellini** → **Adicionar**.
2. **Escolher professor** → **Ana Professora** → **Escolher**.
3. **Salvar vínculos**.

**Resultado esperado:** o caso aparece com os alunos e a professora. A partir de agora, **só** esses três (além da gestão e da assistida) enxergam o caso.
**Teste negativo:** salvar sem professor → "Escolha o professor orientador."

### 4. Criar atividade (Professor)

Saia e entre como **Professor** → `P0001` / `Senha@123`

Caminho: **Casos** → **Ação de Alimentos** → aba **Atividades** → **Criar atividade +**

| Campo | Valor de teste |
| --- | --- |
| Título da atividade | Elaborar petição inicial de alimentos |
| Descrição | Redigir a petição inicial com os fatos relatados, o pedido de alimentos provisórios e a lista de documentos anexos. |
| Observação | Use o modelo da pasta do NPJ e confira o valor das despesas. |
| Prazo de entrega | daqui a 7 dias |
| Destinatário | Pedro Aluno |

Toque em **Criar**.
**Resultado esperado:** a atividade aparece na lista como **No prazo**.

### 5. Evento do caso (Professor)

Nesta versão **não existe um formulário separado de "Criar evento"**. O evento de prazo nasce junto com a atividade (requisito RF09): ao criar a atividade do passo 4, o sistema gera o evento **"Entrega: Elaborar petição inicial de alimentos"** na data do prazo.

Caminho: no mesmo caso, aba **Eventos** (ou atalho **Eventos** na tela inicial).
**Resultado esperado:** o evento aparece em "Próximos eventos". Para mostrar audiências, abra o caso **2026.0841-A — Ação de Alimentos e Guarda**, que já tem a "Audiência de Conciliação e Medição" do seed.

### 6. Criar orientação (Professor)

No caso **Ação de Alimentos** → aba **Orientações** → **Registrar orientação +**

| Campo | Valor de teste |
| --- | --- |
| Assunto da orientação | Atenção ao binômio necessidade x possibilidade |
| Orientação do professor | Na petição, demonstrem as despesas das crianças e o que se sabe sobre a renda do pai. Juntem os comprovantes escolares e de saúde. |
| Destinatários | Pedro Aluno e Yvina Bellini |

Toque em **Registrar**.
**Resultado esperado:** a orientação aparece em "Atuais" para o professor e para os dois alunos.

### 7. Registrar atendimento (Professor)

No caso → aba **Atendimentos** → **Registrar atendimento**

| Campo | Valor de teste |
| --- | --- |
| Assunto | Conferência dos documentos da assistida |
| Descrição | Conferidos as certidões de nascimento e os comprovantes. Falta o comprovante de residência. |
| Participantes | Ana Professora, Joana Pereira da Silva |
| Data / Horário | hoje, 10:00 às 10:30 |
| Modalidade / Local | Presencial / NPJ UNINASSAU - sala 402 |

**Resultado esperado:** o atendimento aparece na lista com "Registrado por Ana Professora".

### 8. Registrar atendimento (Aluno)

Saia e entre como **Aluno** → `20260001` / `Senha@123`

Caminho: **Casos** → **Ação de Alimentos** → aba **Atendimentos** → **Registrar atendimento**

| Campo | Valor de teste |
| --- | --- |
| Assunto | Retorno sobre o comprovante de residência |
| Descrição | A assistida enviou o comprovante de residência pelo e-mail do NPJ. Documentação completa para a petição. |
| Participantes | Pedro Aluno, Joana Pereira da Silva |
| Data / Horário | hoje, 14:00 às 14:20 |
| Modalidade / Local | Online / Google Meet |

**Resultado esperado:** o atendimento aparece na lista, registrado por Pedro Aluno.
**Teste de permissão:** entre como **Lucas Almeida** (`20260102`): o caso "Ação de Alimentos" **não aparece**, porque ele não está vinculado.

### 9. Devolver a atividade preenchida (Aluno)

Ainda como **Pedro Aluno**: no caso → aba **Atividades** → **Elaborar petição inicial de alimentos**

- Descrição do trabalho realizado: `Petição inicial redigida com os fatos, o pedido de alimentos provisórios e a lista de documentos.`
- Toque em **Entregar**.

**Resultado esperado:** status **Entregue**. O botão **Desfazer entrega** fica disponível por 24 horas.
**Opcional:** na aba **Orientações**, a orientação do passo 6 está visível para o aluno.

### 10. Professor devolve a atividade para correção (Professor)

Entre como **Professor** (`P0001`). Atalho **Atividades** na tela inicial (ou: caso → aba **Atividades**) → abra a atividade entregue.

1. Toque em **Devolver para revisão**.
2. O que precisa ser revisado: `Faltou fundamentar o pedido com o art. 1.694 do Código Civil e indicar o valor pretendido.`
3. Novo prazo (opcional): daqui a 3 dias.
4. Toque em **Devolver**.

**Resultado esperado:** status **Revisão solicitada**. O comentário vira automaticamente uma orientação **"Revisar: Elaborar petição inicial de alimentos"**, enviada só para o Pedro.

### 11. Nova entrega e validação (Aluno → Professor)

1. Como **Pedro Aluno**: abra a atividade (aviso laranja de revisão), ajuste o texto e toque em **Entregar** de novo.
2. Como **Ana Professora**: abra a atividade e toque em **Validar**.

**Resultado esperado:** status **Validada**, com a data da validação.

### 12. Visão do assistido

Entre como **Pessoa atendida** → CPF `529.982.247-25` e a **senha provisória** do passo 1.

**Resultado esperado:** a Joana vê **só o próprio caso**, com as abas Visão Geral, Eventos, Atendimentos e Documentos (sem atividades nem orientações internas).
**Opcional:** na aba **Documentos**, **Anexar novo documento +** com um PDF qualquer (até 16 MB).

### 13. Alterar a situação e encerrar o caso (Professor ou Gestão)

Como **Ana Professora**: caso → **Visão Geral** → **Alterar a situação do caso** → **Encerrado** → justificativa `Acordo homologado em audiência.` → confirmar.

**Resultado esperado:** o caso vai para **Encerrado** e fica só para consulta.
**Teste de permissão:** a professora **não consegue reabrir** ("Só a gestão do NPJ pode reabri-lo"). Como **Gestão**, em **Casos** → caso → **Alterar a situação do caso**, é possível reabrir.

### 14. Painel e consultas da gestão

Como **Gestão** (`gestao@sgpj.local`):

- **Tela inicial:** indicadores (atendimentos no mês, novos casos, casos ativos, encerrados, atividades pendentes, prazos próximos) e gráficos de casos por situação e por professor.
- **Casos:** filtros por situação, estudante responsável e professor orientador, e busca por nº do processo, nome do caso ou assistido.
- **Atendimentos:** histórico de todos os atendimentos, incluindo as triagens que ainda não viraram caso.
- **Cadastros:** listas de assistidos, alunos e professores, com **+ Cadastrar aluno** / **+ Cadastrar professor** (senha provisória gerada pelo sistema).

---

## 5. Regras de negócio demonstradas

- Cada perfil só vê o que lhe cabe: aluno e professor apenas os casos vinculados; assistido apenas os próprios casos.
- O assistido não abre casos: a gestão registra o atendimento inicial e decide a abertura.
- Todo caso tem um professor orientador e pelo menos um aluno.
- Só o professor cria atividades e orientações; só o aluno entrega atividades; a entrega pode ser desfeita em até 24 horas.
- Devolver para revisão gera uma orientação automática para o aluno.
- Caso encerrado bloqueia novos registros e vínculos; só a gestão reabre.
- Ações relevantes ficam no histórico do caso (quem fez e quando).
- Senhas com hash, autenticação por token JWT e checagem de perfil em todas as rotas da API.

## 6. Fora do escopo desta versão (evolução futura)

- Formulário avulso para criar eventos e audiências (hoje os eventos vêm das atividades e do seed).
- Envio de arquivo junto com a entrega da atividade.
- Recuperação de senha e primeiro acesso por e-mail real (as telas existem, com fluxo simplificado).
- Notificações, integração com tribunais e assinatura digital.

## 7. Estrutura do repositório

```
PJ-Uninassau/
├── backend/
│   ├── app/
│   │   ├── auth/          # JWT e decorators de permissão (@role_required)
│   │   ├── models/        # Usuario, Assistido, Aluno, Professor, Caso, Atendimento, Atividade...
│   │   ├── routes/        # Endpoints REST em /api
│   │   ├── schemas/       # Validação com Marshmallow
│   │   └── services/      # Regras de negócio
│   ├── migrations/        # Migrações Alembic
│   ├── tests/             # pytest
│   ├── seed.py            # Contas e dados de demonstração
│   └── run.py
├── frontend/
│   └── src/
│       ├── api/           # Chamadas à API (Axios)
│       ├── auth/          # Login, rotas protegidas por perfil
│       ├── components/    # Componentes reutilizáveis
│       └── pages/         # Telas por perfil: assistido, aluno, professor, gestao
└── docker-compose.yml
```
