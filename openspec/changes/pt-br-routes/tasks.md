# Tasks

> Cada grupo é um commit. Frontend: `docker compose run --rm --no-deps frontend npx vitest run` e `npm run type-check`.

## 1. Artefatos da change — `docs(openspec): propõe change pt-br-routes`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate pt-br-routes --strict` sem erros

## 2. Painel — `refactor(frontend): /overview vira /painel`

- [x] 2.1 Mover a página, home de gestor/síndico e o item do menu. Testes de `auth-routes` usam `/painel`

## 3. Moradores — `refactor(frontend): /residents vira /moradores`

- [x] 3.1 Mover a página e o item do menu. Testes usam `/moradores`

## 4. Visitantes — `refactor(frontend): /visitors vira /visitantes`

- [ ] 4.1 Mover a página e o item do menu. Testes usam `/visitantes`

## 5. Veículos e acessos — `refactor(frontend): /vehicles vira /veiculos e /access-control vira /acessos`

- [ ] 5.1 Mover as duas páginas e os itens do menu. Testes usam `/veiculos` e `/acessos`

## 6. Redirects — `feat(frontend): rotas antigas redirecionam para o pt-BR`

- [ ] 6.1 `next.config.js` redireciona as cinco URLs antigas. Teste lê a mesma lista

## 7. Documentação — `docs(ux): navegação pt-BR está no ar`

- [ ] 7.1 Atualizar `docs/ux/NAVIGATION.md` e a pendência do `RBAC.md`

## Workflow follow-up

- Arquivar a change e marcar C9 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change pt-br-routes`.
