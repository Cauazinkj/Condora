# Design

## Context

Ver proposal.md — Why. As páginas estão em `app/(dashboard)/`. O grupo não entra na URL. O middleware decide pelo `auth-routes.ts`.

## Goals / Non-Goals

**Goals:**

- URL nova no lugar da antiga, com redirect permanente.

**Non-Goals:**

- Mudar API, textos de formulário ou permissão de papel.
- Renomear `/portaria`, `/minha-unidade` e `/admin/condominios`.

## Decisions

1. **Um commit por rota**, e veículos junto com acessos, como no plano. Cada commit move a pasta, troca o link do menu e a entrada em `GESTAO_ROUTES` e nos testes. Assim o middleware não deixa a URL nova aberta para qualquer papel (`isRouteAllowed` libera o que não conhece).
2. **Redirects por último**, em `next.config.js`, `permanent: true` (308). A lista mora em `frontend/legacy-redirects.json` para o teste e o Next lerem o mesmo arquivo.
3. **Label do menu "Overview" vira "Painel".** As outras já estão em português.

## Risks / Trade-offs

- [Bookmark antigo entre o rename e o redirect] → os commits são seguidos; o último liga o redirect antes do archive.

## Migration Plan

Nenhuma de banco. Deploy é o frontend.

## Open Questions

_Nenhuma._
