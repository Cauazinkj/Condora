# Design

## Context

Ver proposal.md — Why. Pontos do código que moldam a abordagem:

- `app/core/config.py` lê `DATABASE_URL`/`REDIS_URL` uma vez (`lru_cache`), e `app/db/database.py` cria o `engine` no import.
- `app/core/redis.py` guarda um cliente Redis global.
- `pytest-asyncio` 0.23 cria um event loop novo por teste; pools de conexão asyncpg/Redis ficam presos ao loop em que foram abertos.
- `alembic/env.py` sempre usa `settings.DATABASE_URL`.

## Goals / Non-Goals

**Goals:**
- `docker compose run --rm backend pytest` roda unitários + integração sem tocar o banco de dev.
- Escrever um teste de endpoint autenticado em poucas linhas.

**Non-Goals:**
- Testes de frontend ou e2e.
- Cobertura dos endpoints além de auth (cada change C3+ traz os seus).
- CI remoto (D-31: ambiente local).

## Decisions

1. **Variáveis de ambiente trocadas no `backend/conftest.py` raiz, antes de qualquer import de `app`.** `DATABASE_URL` vira `TEST_DATABASE_URL` ou, se ausente, a mesma URL com sufixo `_test` no nome do banco; `REDIS_URL` vira DB `/15`; `DEBUG=false` para não poluir a saída com SQL. Como settings e engine são criados no import, essa é a única forma de garantir que nada aponte para o banco de dev. Alternativa descartada: `dependency_overrides` de `get_db` — não cobriria Redis, `alembic/env.py` nem o engine usado fora de requests.
2. **Banco de teste criado e migrado uma vez por sessão** (fixture síncrona de sessão: `CREATE DATABASE` se não existir + `alembic.command.upgrade("head")`). Testa de quebra a cadeia da C1 a cada execução.
3. **Isolamento por TRUNCATE em vez de rollback de transação.** Os endpoints fazem `commit` via `get_db`; rollback exigiria savepoints aninhados e mexer no `get_db`. Antes de cada teste de integração: `TRUNCATE ... RESTART IDENTITY CASCADE` em todas as tabelas menos `alembic_version` e `FLUSHDB` no Redis 15. Custo: milissegundos com tabelas vazias.
4. **Conexões liberadas ao fim de cada teste** (`engine.dispose()` + `close_redis()`), para que o próximo teste, em outro event loop, abra conexões novas. Alternativa descartada: atualizar `pytest-asyncio` para usar loop de sessão — muda dependência e semântica dos testes unitários existentes sem necessidade.
5. **Cliente via `httpx.ASGITransport`** chamando o `app` em memória. O `lifespan` não roda (Redis conecta sob demanda em `get_redis`), e os cookies `HttpOnly` ficam no cookie jar do cliente, como num navegador.
6. **Factories como funções async simples** em `tests/factories.py` (sem lib nova), com CPF/e-mail únicos por contador. Senha padrão conhecida para o helper de login.

## Risks / Trade-offs

- [Rodar integração sem `db`/`redis` de pé] → a fixture de sessão falha com mensagem explícita pedindo `docker compose up -d db redis`; unitários continuam rodando com `--no-deps` porque a fixture só é ativada em `tests/integration/`.
- [TRUNCATE esquecer tabela nova] → lista de tabelas lida do `Base.metadata`, não escrita à mão.
- [Rate limit por IP compartilhado entre testes] → Redis 15 é limpo antes de cada teste.
