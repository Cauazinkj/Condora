# Tasks

> Cada grupo é um commit. Testes rodam no container: `docker compose run --rm backend pytest -q`.

## 1. Artefatos da change — `docs(openspec): propõe change alembic-only-migrations`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate alembic-only-migrations --strict` sem erros

## 2. Migration base — `build(db): migration 000 cria schema inicial antes da 001`

- [x] 2.1 Criar `backend/alembic/versions/000_initial_schema.py` com as 8 tabelas no estado anterior à `001` e apontar `down_revision` da `001` para `"000"`
- [x] 2.2 Adicionar `backend/tests/unit/test_alembic_chain.py` (uma base `000`, um head) e verificar que `pytest` passa
- [x] 2.3 Em banco vazio, verificar `alembic upgrade head` sem erro, `alembic check` sem diferenças, `alembic downgrade base` e novo `upgrade head` sem erro

## 3. Startup sem create_all — `refactor(backend): remove create_all do startup`

- [x] 3.1 Remover `Base.metadata.create_all` do `lifespan` em `backend/app/main.py` e verificar que `pytest` passa (`tests/unit/test_startup.py`)
- [x] 3.2 Com banco migrado, subir o backend e verificar `GET /health` → 200

## 4. Migration no start do container — `build(docker): backend aplica alembic upgrade head ao subir`

- [x] 4.1 Alterar `command` do serviço `backend` no `docker-compose.yml` para rodar `alembic upgrade head` antes do `uvicorn`
- [x] 4.2 Com volume do banco vazio, rodar `docker compose up -d backend` e verificar que as tabelas existem e `GET /health` → 200

## 5. Documentação — `docs: README com fluxo de migration só por Alembic`

- [ ] 5.1 Atualizar a seção de migrations do `README.md` (sem `create_all`, migration no start do container, `alembic stamp head` para bancos antigos) e verificar que os comandos documentados rodam

## Workflow follow-up

- Arquivar a change com `/opsx-archive` e marcar C1 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change alembic-only-migrations`.
