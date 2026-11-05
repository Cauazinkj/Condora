# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q`.

## 1. Artefatos da change — `docs(openspec): propõe change visitante-registrado-por`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate visitante-registrado-por --strict` sem erros

## 2. Migration — `build(db): migration 004 adiciona registrado_por em visitantes`

- [x] 2.1 Criar `004`, FK nula para `moradores` com `ON DELETE SET NULL` e índice; a cadeia do Alembic inclui `004`. Sem seeder

## 3. Listagem — `feat(visitantes): morador lista só quem cadastrou ou autorizou`

- [x] 3.1 `POST /visitantes` grava `registrado_por_id`; `GET` do morador filtra por cadastro ou QR autorizado, dentro do condomínio
- [x] 3.2 Testes: morador não vê visitante do vizinho; vê o que cadastrou; vê o que autorizou e outro cadastrou; gestor continua vendo o condomínio

## 4. Documentação — `docs(rbac): registra autor do visitante`

- [ ] 4.1 Atualizar `docs/domain/RBAC.md` e `docs/product/ACTION_PLAN.md` tirando o buraco "sem change dona"

## Workflow follow-up

- Arquivar a change: `docs(openspec): arquiva change visitante-registrado-por`.
