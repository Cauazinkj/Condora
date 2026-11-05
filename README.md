# 🏢 Condomínio Digital — MVP

Sistema de gestão condominial com controle de acesso via QR Code.

---

## 🗂️ Estrutura do Projeto

```
condominio-mvp/
├── backend/                  # API FastAPI (Python)
│   ├── app/
│   │   ├── api/v1/endpoints/ # Rotas HTTP
│   │   ├── core/             # Config, segurança (JWT)
│   │   ├── db/               # Conexão com banco
│   │   ├── models/           # Tabelas do banco (SQLAlchemy)
│   │   ├── schemas/          # Validação de dados (Pydantic)
│   │   ├── services/         # Lógica de negócio
│   │   └── main.py           # Ponto de entrada
│   ├── alembic/              # Migrations do banco
│   ├── tests/                # Testes unitários e de integração
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                 # App Next.js (React + TypeScript)
│   └── src/
│       ├── app/              # Páginas (App Router)
│       │   ├── login/        # Tela de login
│       │   └── dashboard/    # Área logada
│       ├── components/       # Componentes reutilizáveis
│       ├── hooks/            # Hooks customizados (useAuth)
│       ├── lib/              # Cliente HTTP (Axios)
│       ├── services/         # Chamadas à API
│       └── types/            # Tipos TypeScript
│
├── docker-compose.yml        # Orquestra todos os serviços
├── .env.example              # Variáveis de ambiente (copie para .env)
├── docs/                     # Engenharia de produto (escopo, DB, segurança, UX)
│   ├── product/              # Escopo, roadmap, segurança, decisões pendentes
│   ├── domain/               # Regras de negócio, RBAC, glossário
│   ├── data/                 # schema.dbml + Mermaid + dicionário
│   ├── ux/                   # Navegação e fluxos
│   └── adr/                  # Decisões arquiteturais
└── openspec/                 # Specs comportamentais (Requirement + Scenario)
```

> **Engenharia:** comece por [`docs/README.md`](./docs/README.md). O MVP oficial ainda está em review (`docs/product/DECISIONS_PENDING.md`).

---

## 🚀 Como rodar localmente

### Pré-requisitos
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado
- [Git](https://git-scm.com/) instalado

### Passo a passo

```bash
# 1. Clone o projeto
git clone <url-do-repo>
cd condominio-mvp

# 2. Crie o arquivo de variáveis de ambiente
cp .env.example .env
# Edite o .env com suas configurações (especialmente SECRET_KEY)

# 3. Suba todos os serviços com Docker
docker-compose up --build

# Aguarde os containers iniciarem (~1 minuto na primeira vez)
```

Após subir:
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8001
- **Documentação Swagger**: http://localhost:8001/docs
- **Banco de dados**: localhost:5432

---

## ⚙️ Rodando sem Docker (desenvolvimento)

### Backend

```bash
cd backend

# Crie e ative o ambiente virtual Python
python -m venv venv
source venv/bin/activate        # Linux/Mac
# ou: venv\Scripts\activate     # Windows

# Instale as dependências
pip install -r requirements.txt

# Configure o banco (PostgreSQL deve estar rodando)
# Certifique-se que o .env está preenchido

# Rode as migrations
alembic upgrade head

# Inicie o servidor
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend

# Instale as dependências
npm install

# Inicie o servidor de desenvolvimento
npm run dev
```

---

## 🗃️ Banco de Dados — Migrations com Alembic

O schema do banco é criado e alterado **só pelo Alembic**, em todos os ambientes (D-30). O backend não cria tabelas ao iniciar.

Com Docker, o container do backend roda `alembic upgrade head` antes de subir a API, então um banco vazio já sai pronto. Para rodar comandos manualmente:

```bash
# Aplicar migrations pendentes
docker compose run --rm backend alembic upgrade head

# Conferir se os models e o banco estão iguais (deve dizer "No new upgrade operations detected")
docker compose run --rm backend alembic check

# Gerar uma nova migration após alterar um model
docker compose run --rm backend alembic revision --autogenerate -m "adiciona campo X na tabela Y"

# Voltar uma migration / ver histórico
docker compose run --rm backend alembic downgrade -1
docker compose run --rm backend alembic history
```

Sem Docker, rode os mesmos comandos `alembic ...` dentro de `backend/`.

> ⚠️ **Banco criado antes da migration `000`** (quando o `main.py` ainda rodava `create_all`): as tabelas já existem, então rode **uma vez** `docker compose run --rm backend alembic stamp head` para marcar o banco como atualizado. Em caso de dúvida, apague o volume (`docker compose down -v`) e suba de novo.

### Testes

```bash
# Unitários (não precisam de banco)
docker compose run --rm --no-deps backend pytest -q tests/unit

# Todos, incluindo integração (API + PostgreSQL + Redis reais)
docker compose up -d db redis
docker compose run --rm backend pytest -q
```

Os testes de integração **nunca usam o banco de desenvolvimento**: rodam no banco `<POSTGRES_DB>_test` (criado e migrado automaticamente) e no Redis database `15`, ambos limpos antes de cada teste. Para usar outro banco, defina `TEST_DATABASE_URL`.

Para escrever um teste de endpoint, use as fixtures de `backend/tests/integration/conftest.py` e as factories de `backend/tests/factories.py`:

```python
async def test_porteiro_ve_resumo(client, login_como):
    await login_como("porteiro")
    resposta = await client.get("/api/v1/portaria/resumo")
    assert resposta.status_code == 200
```

---

## 📡 Endpoints da API (MVP)

### Autenticação
| Método | Rota              | Descrição              |
|--------|-------------------|------------------------|
| POST   | /api/v1/auth/login    | Login (retorna JWT)    |
| POST   | /api/v1/auth/refresh  | Renova o access token  |

### Moradores
| Método | Rota                      | Descrição              |
|--------|---------------------------|------------------------|
| GET    | /api/v1/moradores         | Listar (paginado)      |
| POST   | /api/v1/moradores         | Criar                  |
| GET    | /api/v1/moradores/{id}    | Buscar por ID          |
| PATCH  | /api/v1/moradores/{id}    | Atualizar parcialmente |
| DELETE | /api/v1/moradores/{id}    | Desativar (soft delete)|

### Visitantes & QR Code
| Método | Rota                                   | Descrição              |
|--------|----------------------------------------|------------------------|
| GET    | /api/v1/visitantes                     | Listar                 |
| POST   | /api/v1/visitantes                     | Cadastrar              |
| POST   | /api/v1/visitantes/{id}/qrcode         | Gerar QR de acesso     |
| POST   | /api/v1/visitantes/validar-qr          | Validar QR na portaria |

---

## 🧪 Rodando os Testes

```bash
cd backend
pytest tests/ -v
```

---

## 🗺️ Roadmap — Próximas Etapas

> Fonte de verdade: [`docs/product/ROADMAP.md`](./docs/product/ROADMAP.md) (MVP oficial em review).

### Fase 0 (atual) — documentação e segurança
- [x] Escopo, regras, RBAC, ERD (DBML + Mermaid), navegação, ADRs
- [ ] Review de decisões (`docs/product/DECISIONS_PENDING.md`)
- [ ] Congelar MVP oficial

### Fase 1 — MVP (candidato)
- Auth, RBAC, tenant isolation, moradores, visitantes/QR, portaria com câmera, logs
- Hardening de IDs/PII conforme `docs/product/SECURITY.md`

### Fase 2
- Veículos/TAG RFID, fotos, push, app mobile

### Fase 3
- Financeiro, reservas, hardware, facial, SaaS multi-tenant completo

---

## 🔐 Geração de SECRET_KEY segura

```bash
# No terminal, gere uma chave aleatória segura:
openssl rand -hex 32
```

Cole o resultado no seu `.env` como `SECRET_KEY`.

---

## 📚 Tecnologias Utilizadas

| Camada       | Tecnologia                    | Versão  |
|-------------|-------------------------------|---------|
| Backend      | Python + FastAPI              | 3.12 / 0.111 |
| ORM          | SQLAlchemy (async)            | 2.0     |
| Migrations   | Alembic                       | 1.13    |
| Banco        | PostgreSQL                    | 16      |
| Cache        | Redis                         | 7       |
| Auth         | JWT (python-jose + bcrypt)    | -       |
| Frontend     | Next.js + TypeScript          | 14      |
| Estilo       | Tailwind CSS                  | 3.4     |
| Data fetching| TanStack Query                | 5       |
| Formulários  | React Hook Form + Zod         | -       |
| Containers   | Docker + Docker Compose       | -       |
