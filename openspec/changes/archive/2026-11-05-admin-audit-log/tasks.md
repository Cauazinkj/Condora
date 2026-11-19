# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q`.

## 1. Artefatos da change — `docs(openspec): propõe change admin-audit-log`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate admin-audit-log --strict` sem erros

## 2. Migration — `build(db): migration 007 cria audit_logs`

- [x] 2.1 Tabela sem colunas de PII. Cadeia do Alembic inclui `007`

## 3. Serviço — `feat(backend): registra ação de admin sem PII`

- [x] 3.1 Model `AuditLog` e `registrar_acao_admin`. Teste unitário: ator que não é admin não grava; admin grava ação e condomínio, sem CPF

## 4. Endpoints — `feat(admin): ações de bypass geram audit log`

- [x] 4.1 Moradores, visitantes, QR, unidades e troca de papel chamam o serviço quando o ator é admin

## 5. Teste de integração — `test(admin): ação de admin gera audit log sem PII`

- [x] 5.1 Admin altera morador e a linha aponta ator, ação e condomínio. Gestor no próprio condomínio não gera linha. A linha não contém CPF, senha nem token

## 6. Documentação — `docs(rbac): registra audit log do admin`

- [x] 6.1 Nota em `docs/domain/RBAC.md`

## Workflow follow-up

- Arquivar a change e marcar C8 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change admin-audit-log`.
