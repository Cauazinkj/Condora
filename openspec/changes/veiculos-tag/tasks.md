# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q -p no:cacheprovider`. Frontend: `docker compose run --rm --no-deps frontend npx vitest run` e `npm run type-check`.

## 1. Artefatos da change — `docs(openspec): propõe change veiculos-tag`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate veiculos-tag --strict` sem erros

## 2. Listagem e criação — `feat(veiculos): lista e cria veículo por public_id`

- [x] 2.1 `GET` e `POST /api/v1/veiculos` com `public_id`. Teste: gestor cria no próprio condomínio, outro condomínio é 404, TAG vazia repete, placa duplicada é 409, morador lista só o próprio

## 3. Edição e desativação — `feat(veiculos): edita e desativa veículo`

- [x] 3.1 `PATCH` e `DELETE` com soft delete. Teste: vizinho do mesmo condomínio recebe 403, outro condomínio tem o mesmo 404 de id inexistente, porteiro recebe 403 na escrita, inativo some da lista, admin grava audit sem placa

## 4. Types e service — `feat(frontend): types e service de veículos`

- [ ] 4.1 `veiculos.service` chama `/veiculos`. O type-check passa

## 5. Página — `feat(frontend): página /veiculos lista e cadastra`

- [ ] 5.1 A página lista, cria, edita e desativa. O type-check passa

## 6. Documentação — `docs(domain): veículos entram no dicionário`

- [ ] 6.1 `docs/data/DATA_DICTIONARY.md` deixa de tratar a tabela como fora do MVP

## Workflow follow-up

- Sincronizar as delta specs, arquivar a change e marcar C11 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change veiculos-tag`.
