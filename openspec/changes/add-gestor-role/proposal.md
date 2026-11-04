# Proposal

## Why

O papel `gestor` (D-03) está nas specs desde a C0 (`auth`, `moradores`, `tenancy`, `portaria`, `frontend`), mas o código só conhece `admin`, `sindico`, `porteiro` e `morador`: nenhuma rota de gestão aceita gestor, e criar um gestor hoje gera um usuário sem condomínio. Além disso, `POST /api/v1/moradores` aceita qualquer texto em `tipo`, violando o cenário "Unknown role rejected" (422). Sem o gestor, quem opera o condomínio precisa ser síndico ou admin da plataforma.

## What Changes

- `gestor` passa a ser papel válido; `tipo` fora dos cinco papéis responde **422** no cadastro e na troca de papel.
- Gestor é vinculado ao condomínio **sem unidade**, como o porteiro (`condominio_id` obrigatório).
- Gestor tem as **mesmas permissões do síndico** (D-03): listar usuários e unidades do condomínio, ler perfil de usuário do condomínio, gerar QR.
- Gestor e síndico passam a **criar e desativar usuários do próprio condomínio** (antes só admin). Criar `admin` → 403; unidade ou usuário de outro condomínio → 404 (D-11).
- `GET /api/v1/portaria/acessos-recentes` abre para gestor e síndico (leitura, próprio condomínio). `/portaria/resumo` continua só do porteiro.
- Frontend: `gestor` nos tipos, na home e nas rotas de gestão (as rotas atuais em inglês ficam até a C9) e no formulário de cadastro.
- Frontend ganha **Vitest** para testes unitários de lógica pura, começando por `auth-routes`.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto — os requisitos de gestor já foram sincronizados nas specs na C0. Esta change os implementa (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `gestor` (passa a existir em runtime); `sindico` (ganha criar/desativar no próprio condomínio e acessos recentes); `admin` sem mudança; `porteiro` e `morador` continuam com 403 nas rotas de gestão.
- **Tenant isolation:** na criação por gestor/síndico, o `condominio_id` do corpo é ignorado e substituído pelo do usuário logado; recursos de outro condomínio nos fluxos novos respondem 404. O 404 cross-tenant em `GET`/`PATCH /moradores/{id}` e demais rotas fica para a C4.
- **Migrations:** nenhuma — `moradores.tipo` é `String(20)` sem enum nem check.
- **Redis:** sem mudança.
- **Código:** `backend/app/core/roles.py` (novo), `deps.py`, `schemas.py`, endpoints `moradores`, `condominios`, `admin`, `visitantes`, `portaria`; frontend `lib/auth-routes.ts`, types, página de cadastro de usuários e `package.json`.
