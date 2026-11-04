# Proposal

## Why

D-30 decidiu que o banco evolui **só por Alembic**, inclusive em ambiente local. Hoje o `main.py` roda `Base.metadata.create_all` no startup, e as migrations não conseguem criar o banco sozinhas: num Postgres vazio, `alembic upgrade head` falha na `001` com `relation "moradores" does not exist`, porque nenhuma migration cria as tabelas base. Enquanto isso não for corrigido, nenhuma change seguinte (gestor, `public_id`, audit) pode entregar migration confiável.

## What Changes

- Nova migration **`000`** cria o schema inicial (tabelas no estado anterior à `001`); a `001` passa a depender dela.
- `alembic upgrade head` num banco vazio chega a um schema **idêntico aos models** (sem diferença no autogenerate).
- **BREAKING (local):** remove `create_all` do startup do backend. Bancos locais criados pelo `create_all` precisam de `alembic stamp head` uma vez.
- Container do backend aplica `alembic upgrade head` antes de subir o servidor, para o ambiente local nunca ficar sem tabelas.
- Teste unitário garante cadeia de migrations linear (uma base, um head).
- README documenta o fluxo de migration e o `stamp` para bancos antigos.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

- `project`: novo requisito de schema gerenciado só por migrations, criável do zero.

## Impact

- **Papéis afetados:** nenhum (infra).
- **Tenant isolation:** sem mudança de comportamento; colunas `condominio_id` continuam vindo da `002`.
- **Redis:** não. **Migrations:** sim — nova `000`; `001` muda só o `down_revision`.
- **Código:** `backend/app/main.py`, `backend/alembic/versions/`, `docker-compose.yml`, `backend/tests/unit/`, `README.md`.
