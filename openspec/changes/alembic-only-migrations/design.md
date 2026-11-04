# Design

## Context

Ver proposal.md — Why. Cadeia atual: `001` (unidade nullable) → `002` (`condominio_id`) → `003` (`token_acesso`), com `001` sem `down_revision`. As tabelas base nunca tiveram migration; sempre vieram do `create_all` no `lifespan` de `backend/app/main.py`.

## Goals / Non-Goals

**Goals:**
- Banco vazio → `alembic upgrade head` → schema igual aos models (`alembic check` limpo).
- Backend nunca cria tabela sozinho.
- `docker compose up` em volume vazio continua funcionando sem passo manual.

**Non-Goals:**
- Mudar qualquer coluna ou regra de negócio (isso é das changes C3+).
- Banco de teste isolado para pytest (change `backend-test-foundation`, C2).

## Decisions

1. **Nova migration `000` antes da `001`, em vez de reescrever o histórico.** A `000` cria as 8 tabelas no estado *anterior* à `001` (`moradores.unidade_id` NOT NULL; sem `condominio_id`; `acessos_qr` sem `token_acesso` e com `codigo_qr` NOT NULL). A `001` ganha `down_revision = "000"`. Alternativa descartada: apagar 001–003 e gerar uma migration única — invalidaria bancos já carimbados em `003` e apagaria o histórico das decisões de tenant.
2. **Bancos criados pelo `create_all` recebem `alembic stamp head`.** Eles já têm o schema final; rodar a `000` neles falharia por tabela existente. Como D-31 limita o ambiente a local, basta documentar o comando no README.
3. **Migration no start do container**, via `command` do serviço `backend` no `docker-compose.yml` (`alembic upgrade head && uvicorn ...`). Alternativa descartada: rodar migration no `lifespan` da aplicação — com várias réplicas, todas tentariam migrar ao mesmo tempo; o passo separado também é o que um deploy real faria.
4. **Teste unitário sem banco para a cadeia** (`ScriptDirectory` do Alembic: uma base `000`, um head). A verificação com Postgres real (`upgrade` → `check` → `downgrade base` → `upgrade`) roda via `docker compose run` e fica registrada nas tasks; automatizar como teste de integração é escopo da C2.

## Risks / Trade-offs

- [Desenvolvedor com banco antigo roda `upgrade` e recebe erro de tabela existente] → README traz `alembic stamp head`; mensagem do erro é explícita.
- [`000` divergir sutilmente dos models (nome de constraint, índice)] → `alembic check` após `upgrade head` precisa sair limpo; é critério de aceite da task.
- [Start do container mais lento] → `upgrade head` sem pendências leva menos de 1 s.
