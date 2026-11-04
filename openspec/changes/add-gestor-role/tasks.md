# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q` (com `db` e `redis` de pé). Frontend: `docker compose run --rm --no-deps frontend npm test` e `npm run type-check`.

## 1. Artefatos da change — `docs(openspec): propõe change add-gestor-role`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate add-gestor-role --strict` sem erros

## 2. Papel gestor válido — `feat(auth): aceita papel gestor e rejeita tipo desconhecido`

- [x] 2.1 Criar `app/core/roles.py` com os papéis e grupos; `deps.py` e as factories de teste deixam de ter listas próprias
- [x] 2.2 `MoradorCreate` e `TipoUpdateRequest` validam `tipo` contra `TIPOS_VALIDOS` (422)
- [x] 2.3 Cadastro e troca de papel tratam gestor como porteiro: sem unidade, `condominio_id` obrigatório
- [x] 2.4 Testes: unitários dos schemas; integração — login de gestor (200, `tipo=gestor`), admin cria gestor (201 com condomínio, 400 sem), `tipo` desconhecido 422 no cadastro e na troca de papel, troca para gestor sem condomínio 400

## 3. Rename — `refactor(auth): renomeia require_sindico para require_gestao`

- [x] 3.1 Renomear a dependência e seus usos sem mudar comportamento; verificar suíte verde

## 4. Permissões de gestão — `feat(auth): gestor tem as mesmas permissões do síndico`

- [x] 4.1 `require_gestao` e `require_residente` incluem gestor; checagens por tipo em `moradores.py` e `condominios.py` usam `TIPOS_GESTAO`
- [x] 4.2 Testes parametrizados para gestor e síndico: listar usuários e unidades só do próprio condomínio, ler perfil de usuário do condomínio, gerar QR para unidade do condomínio; porteiro e morador recebem 403

## 5. Cadastro no tenant — `feat(moradores): gestor e síndico criam e desativam usuários do condomínio`

- [x] 5.1 `POST /moradores`: aberto a gestão; `tipo=admin` por não-admin 403; `condominio_id` forçado ao do usuário logado; unidade de outro condomínio 404
- [x] 5.2 `DELETE /moradores/{id}`: aberto a gestão; usuário de outro condomínio 404
- [x] 5.3 Testes de integração dos cenários de `moradores` e `tenancy` para gestor e síndico

## 6. Acessos recentes — `feat(portaria): gestor e síndico consultam acessos recentes`

- [x] 6.1 `GET /portaria/acessos-recentes` aceita porteiro, gestor e síndico; usuário sem `condominio_id` recebe 403 (senão o filtro vira `IS NULL` e expõe logs sem condomínio)
- [x] 6.2 Testes: porteiro recebe logs do condomínio em ordem decrescente; gestor só os do próprio condomínio; usuário sem condomínio 403; morador e admin 403; `/portaria/resumo` continua só porteiro

## 7. Testes no frontend — `build(frontend): Vitest para testes unitários`

- [x] 7.1 Adicionar `vitest` como devDependency e script `test`
- [x] 7.2 Testes de caracterização de `lib/auth-routes.ts` (comportamento atual); verificar `npm test` e `type-check`

## 8. Gestor no frontend — `feat(frontend): papel gestor em tipos, rotas e cadastro`

- [x] 8.1 `gestor` em `UserTipo`, `HOME_BY_TIPO` (`/overview`) e nas rotas de gestão de `isRouteAllowed`
- [x] 8.2 Formulário de cadastro oferece Gestor, vinculado por condomínio como o porteiro
- [x] 8.3 Testes de `auth-routes` para gestor; verificar `npm test`, `type-check` e `npm run build`

## 9. Documentação — `docs(rbac): registra implementação do papel gestor`

- [ ] 9.1 Atualizar `docs/domain/RBAC.md` com o estado implementado e as regras de criação no tenant

## Workflow follow-up

- Arquivar a change com `/opsx-archive` e marcar C3 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change add-gestor-role`.
