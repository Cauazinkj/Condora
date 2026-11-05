# Proposal

## Why

O painel ainda abre em `/overview`, `/residents`, `/visitors`, `/vehicles` e `/access-control`. A spec `frontend` (D-20) pede `/painel`, `/moradores`, `/visitantes`, `/veiculos` e `/acessos`, com redirect permanente das rotas antigas para não quebrar bookmark.

## What Changes

- As cinco páginas mudam de pasta e de URL.
- Home de gestor e síndico passa a ser `/painel`.
- Menu e middleware passam a usar os caminhos novos.
- As URLs antigas redirecionam em definitivo para as novas.
- O comportamento das telas não muda.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. Os requisitos já estão na spec `frontend` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `gestor`, `sindico` e `admin` nas rotas de gestão.
- **Tenant isolation, Redis, migrations:** nenhum.
- **Código:** pastas em `frontend/src/app/(dashboard)`, `auth-routes`, sidebar, `next.config.js`.
