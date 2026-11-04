# Proposal

## Why

As próximas changes do plano (C3–C8: gestor, 404 cross-tenant, regras do QR, `public_id`, máscara de CPF, audit) mudam regras de segurança que só podem ser provadas chamando a API com banco e Redis reais. Hoje só existem testes unitários (`QRCodeService`, cadeia do Alembic, startup); não há como subir a API num teste, criar usuários de cada papel nem logar. Sem isso, cada change seguinte teria que reinventar a infraestrutura.

## What Changes

- Testes de integração rodam contra um **banco dedicado** (`<POSTGRES_DB>_test`), criado e migrado com `alembic upgrade head` no início da sessão — o banco de desenvolvimento nunca é tocado.
- Redis de teste em **database separado** (`/15`), limpo a cada teste.
- Estado isolado por teste: tabelas truncadas e conexões liberadas entre testes.
- **Factories** para condomínio, bloco, unidade e usuário de qualquer papel.
- **Cliente HTTP** da API em memória (sem subir servidor) e helper de login por papel via cookies.
- Primeira suíte de integração: **auth** (login, credenciais inválidas, rate limit, `/me`, refresh, logout com blacklist, usuário inativo), cobrindo os cenários da spec `auth`.
- README documenta como rodar unitários e integração.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma — change de ferramental de testes (`skip_specs: true`). Os testes verificam requisitos já existentes em `auth`._

## Impact

- **Papéis afetados:** nenhum em runtime; os testes criam usuários de todos os papéis.
- **Tenant isolation:** sem mudança; factories já criam usuários com `condominio_id` para as changes C4+.
- **Redis / migrations:** nenhuma migration nova; testes usam Redis DB 15.
- **Código:** `backend/conftest.py`, `backend/tests/integration/`, `backend/tests/factories.py`, `README.md`. Nenhum arquivo de `backend/app/` muda.
