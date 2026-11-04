# Tasks

> Cada grupo é um commit. Integração precisa de `docker compose up -d db redis`; depois `docker compose run --rm backend pytest -q`.

## 1. Artefatos da change — `docs(openspec): propõe change backend-test-foundation`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate backend-test-foundation --strict` sem erros

## 2. Ambiente de teste isolado — `test(backend): conftest com banco e Redis de teste isolados`

- [x] 2.1 Em `backend/conftest.py`, trocar `DATABASE_URL` (sufixo `_test` ou `TEST_DATABASE_URL`), `REDIS_URL` (DB 15) e `DEBUG` antes de importar `app`; verificar que unitários continuam passando com `--no-deps`
- [x] 2.2 Criar `backend/tests/integration/conftest.py` com fixture de sessão (cria e migra o banco de teste), limpeza por teste (TRUNCATE + FLUSHDB) e liberação de conexões; verificar com um teste de fumaça que o banco usado termina em `_test` e começa vazio

## 3. Factories — `test(backend): factories de condomínio, bloco, unidade e usuários`

- [x] 3.1 Criar `backend/tests/factories.py` (condomínio, bloco, unidade, usuário de qualquer papel) e verificar com testes que os registros são persistidos com `condominio_id` correto por papel

## 4. Cliente autenticado — `test(backend): cliente HTTP da API e login por papel`

- [x] 4.1 Adicionar fixtures `client` (ASGITransport) e `login_como` (cria usuário do papel e loga via cookies) e verificar com teste que `/api/v1/auth/me` responde 200 para cada papel

## 5. Suíte de auth — `test(auth): login, refresh, logout e blacklist`

- [x] 5.1 Criar `backend/tests/integration/test_auth.py` cobrindo os cenários da spec `auth` (login ok, 401, 429, `/me`, refresh, logout invalida tokens antigos, usuário inativo) e verificar que todos passam

## 6. Documentação — `docs: como rodar testes unitários e de integração`

- [ ] 6.1 Atualizar a seção de testes do `README.md` e verificar que os comandos documentados rodam

## Workflow follow-up

- Arquivar a change com `/opsx-archive` e marcar C2 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change backend-test-foundation`.
