# Tasks

> Change só de specs: sem backend, frontend ou migrations. Cada grupo é um commit.

## 1. Artefatos da change — `docs(openspec): propõe change sync-specs-mvp-decisions`

- [x] 1.1 Validar a change em modo estrito e verificar que passa sem erros: `.\scripts\openspec.ps1 validate sync-specs-mvp-decisions --strict`
- [x] 1.2 Conferir cada delta contra `docs/domain/RBAC.md` e `docs/ux/NAVIGATION.md` e verificar que nenhuma permissão ou rota diverge
- [x] 1.3 Commitar apenas `openspec/changes/sync-specs-mvp-decisions/` e verificar com `git diff --stat HEAD~1`

## 2. Sync de escopo e papéis — `docs(openspec): specs project e auth com gestor, veículos e rotas pt-BR`

- [x] 2.1 Rodar `/opsx-sync` para mesclar as deltas nas specs principais e verificar `.\scripts\openspec.ps1 validate --all`
- [x] 2.2 Commitar só `openspec/specs/project/` e `openspec/specs/auth/` e verificar que o diff contém o requisito "Supported roles"

## 3. Sync de tenancy e moradores — `docs(openspec): specs tenancy e moradores com 404 cross-tenant e gestão por gestor`

- [x] 3.1 Commitar só `openspec/specs/tenancy/` e `openspec/specs/moradores/` e verificar que "Cross-tenant access denial" exige HTTP 404

## 4. Sync de visitantes e portaria — `docs(openspec): specs visitantes e portaria com QR de entrada geral e câmera`

- [x] 4.1 Commitar só `openspec/specs/visitantes/` e `openspec/specs/portaria/` e verificar que o requisito "(pending)" saiu de visitantes e "Camera QR validation" entrou em portaria

## 5. Sync de frontend e proteção de dados — `docs(openspec): specs frontend pt-BR e nova capability data-protection`

- [ ] 5.1 Commitar só `openspec/specs/frontend/` e `openspec/specs/data-protection/` e verificar que `data-protection/spec.md` tem `## Purpose` preenchido (sem `TBD`)

## 6. Contexto do OpenSpec — `docs(openspec): config.yaml reflete papéis, escopo e débitos do MVP`

- [ ] 6.1 Atualizar `context` de `openspec/config.yaml`: endpoints atuais (condominios, portaria), débitos conhecidos (specs à frente do código, ver `docs/product/ACTION_PLAN.md`) e verificar `.\scripts\openspec.ps1 validate --all`

## Workflow follow-up

- Arquivar a change com `/opsx-archive` e commitar: `docs(openspec): arquiva change sync-specs-mvp-decisions`.
- Marcar C0 como ✅ em `docs/product/ACTION_PLAN.md` no mesmo commit do archive.
