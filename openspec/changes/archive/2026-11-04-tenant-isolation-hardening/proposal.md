# Proposal

## Why

A spec `tenancy` (D-11) já exige que recurso de outro condomínio responda 404, como se não existisse, e que papel sem permissão no próprio condomínio responda 403. O código ainda responde 403 no `GET` e no `PATCH /moradores/{id}` de outro condomínio, o que confirma que o id existe. Pior: um QR de outro condomínio é gerado, e a portaria valida o token alheio devolvendo nome e CPF e marcando o QR como usado. A C3 fechou o cadastro e a desativação; o restante do isolamento ficou de pé.

## What Changes

- **BREAKING** `GET` e `PATCH /api/v1/moradores/{id}` de outro condomínio passam de 403 para 404, com o mesmo corpo de "não encontrado". `DELETE` já responde 404.
- A checagem de papel acontece **depois** da de tenant: outro condomínio → 404; mesmo condomínio sem permissão para a operação → 403.
- Usuário que não é admin e não tem `condominio_id` não casa com registro de `condominio_id` nulo. Listagens e `GET /portaria/resumo` recusam com 403 antes da query. `acessos-recentes` já faz isso.
- **BREAKING** `POST /api/v1/visitantes/{id}/qrcode`: visitante de outro condomínio → 404, sem dados do visitante no corpo. Unidade de destino de outro condomínio → 404 "Unidade não encontrada", inclusive para síndico ou gestor **que tem** unidade (hoje a checagem só roda quando não tem, e responde 403).
- **BREAKING** `POST /api/v1/visitantes/validar-qr` com token emitido em outro condomínio responde `valido: false`, com o mesmo motivo de token desconhecido, sem nome, CPF, unidade nem ids. O QR não é consumido e o log não grava o `visitante_id` do outro condomínio.
- Admin continua atravessando tenant. Rotas exclusivas de admin (condomínios, blocos, troca de papel) seguem 403 para os outros papéis, com o mesmo status exista o id ou não.
- Um helper único (`get_in_tenant_or_404`) concentra a regra, no lugar das comparações espalhadas.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. Os requisitos já estão em `tenancy`, `moradores`, `visitantes` e `portaria` desde a C0 (404 cross-tenant, QR de outro condomínio não revela dados, resumo filtrado por `condominio_id`). Esta change os implementa (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `gestor`, `sindico`, `porteiro` e `morador` deixam de ler ou alterar recurso de outro condomínio. `admin` sem mudança de permissão.
- **Tenant isolation:** comparação por `condominio_id`; `NULL` não é igual a `NULL`. Unidade entra pelo condomínio do bloco.
- **Redis:** sem mudança.
- **Migrations:** nenhuma. Por isso fica de fora o cenário "morador lista só visitantes que ele cadastrou": `visitantes` não tem coluna de autoria.
- **Fora desta change:** `public_id` (C6); TTL, unidade opcional, CPF obrigatório e QR para admin (C5); audit log do admin (C8).
- **Código:** `backend/app/core/deps.py`, endpoints `moradores`, `visitantes` e `portaria`, `backend/app/services/qr_service.py`, testes de integração. Frontend não muda.
