# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q`. Frontend: `npm test` e `npm run type-check`.

## 1. Artefatos da change — `docs(openspec): propõe change public-id-external-identifiers`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate public-id-external-identifiers --strict` sem erros

## 2. Migration — `build(db): migration 006 adiciona public_id nas tabelas expostas`

- [x] 2.1 Coluna `public_id` única em condomínios, blocos, unidades, moradores, visitantes, veículos, acessos QR e logs; models geram `uuid4`. Cadeia do Alembic inclui `006`. Sem seeder

## 3. Moradores — `feat(moradores): rotas e respostas usam public_id`

- [x] 3.1 `GET`/`PATCH`/`DELETE /moradores/{public_id}`, troca de papel e `POST` resolvem `public_id`. Resposta não traz PK interna
- [x] 3.2 Testes: PK interna na rota tem o mesmo 404 de um UUID inexistente; listagem e `/me` trazem `public_id`

## 4. Visitantes — `feat(visitantes): rotas e respostas usam public_id`

- [x] 4.1 Visitante, QR e validação usam `public_id`. Unidade de destino informada é `unidade_destino_public_id`
- [x] 4.2 Testes de geração, listagem e validação atualizados

## 5. Condomínios e portaria — `feat(condominios): rotas e respostas usam public_id`

- [ ] 5.1 Condomínio, bloco, unidade e acesso recente usam `public_id`
- [ ] 5.2 Testes desses contratos

## 6. Contrato — `test(backend): respostas não contêm PK interna`

- [ ] 6.1 Um teste percorre moradores, visitantes, condomínios e acessos recentes e recusa as chaves de PK interna

## 7. Frontend — `feat(frontend): types e telas usam public_id`

- [ ] 7.1 Types, formulários, listagens e portaria usam `public_id`. `npm test` e `type-check`

## 8. Documentação — `docs: ADR 0001 marcada como implementada`

- [ ] 8.1 Critério de aceite da ADR e nota no `RBAC.md`

## Workflow follow-up

- Arquivar a change e marcar C6 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change public-id-external-identifiers`.
