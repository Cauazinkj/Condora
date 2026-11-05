# Proposal

## Why

A spec `visitantes` já diz que o morador só vê visitantes que ele cadastrou ou autorizou. A tabela não guarda quem cadastrou, então a listagem devolve todo o condomínio. Sem essa coluna, a regra não tem como ser cumprida.

## What Changes

- `visitantes` ganha `registrado_por_id`, chave para `moradores`, nula. Cadastro novo grava o usuário autenticado.
- `GET /api/v1/visitantes` para `morador` devolve só quem ele cadastrou ou para quem ele gerou QR. Gestor, síndico, porteiro e admin não mudam de escopo.
- Sem seeder: a coluna nasce nula, então visitante antigo continua válido. Não há como descobrir o autor de um registro que já existe.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O requisito "Morador lists own visitors" já está na spec `visitantes` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `morador` passa a ver só os seus. Os outros papéis seguem vendo o condomínio (admin vê todos).
- **Tenant isolation:** o filtro do morador continua dentro do `condominio_id`.
- **Redis:** sem mudança.
- **Migrations:** `004` adiciona a coluna e o índice. Sem backfill.
- **Código:** model `Visitante`, `POST` e `GET /visitantes`, teste da cadeia do Alembic.
