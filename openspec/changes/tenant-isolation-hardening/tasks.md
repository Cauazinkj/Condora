# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q` (com `db` e `redis` de pé). Sem migration e sem mudança de frontend.

## 1. Artefatos da change — `docs(openspec): propõe change tenant-isolation-hardening`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate tenant-isolation-hardening --strict` sem erros

## 2. Helper — `refactor(tenant): helper get_in_tenant_or_404`

- [x] 2.1 Adicionar `pertence_ao_tenant` e `get_in_tenant_or_404` em `app/core/deps.py`, sem trocar os endpoints
- [x] 2.2 Testes unitários: admin passa; mesmo condomínio passa; outro condomínio e recurso ausente dão 404 com o `detail` pedido; `condominio_id` nulo dos dois lados não conta como o mesmo tenant. Verificar `pytest -q tests/unit`

## 3. Moradores por id — `fix(moradores): GET e PATCH por id respondem 404 cross-tenant`

- [x] 3.1 `GET`, `PATCH` e `DELETE /moradores/{id}` usam o helper; o próprio id continua acessível; listagem recusa não-admin sem `condominio_id` com 403
- [x] 3.2 Testes de integração para gestor e síndico: o corpo do 404 de outro condomínio é igual ao de um id inexistente; porteiro recebe 403 no próprio condomínio e 404 no outro; admin lê os dois; usuário sem condomínio lê a si mesmo e recebe 404 num registro de `condominio_id` nulo

## 4. Geração de QR — `fix(visitantes): QR não cruza condomínio`

- [x] 4.1 Visitante ou unidade de outro condomínio respondem 404, com o mesmo corpo de "não encontrado", também para síndico ou gestor que tem unidade; listagem recusa não-admin sem `condominio_id`
- [x] 4.2 Testes de integração dos dois papéis, com e sem unidade, e da listagem

## 5. Validação de QR — `fix(visitantes): validação não revela nem consome QR de outro condomínio`

- [ ] 5.1 `validar_qr` recebe o `condominio_id` do porteiro e, fora do tenant, devolve o mesmo resultado de token desconhecido sem marcar `usado`; porteiro sem condomínio recebe 403 e o service não roda
- [ ] 5.2 Testes: resposta sem nome, CPF, unidade e ids; o QR segue válido para o porteiro do condomínio que o emitiu; log sem `visitante_id` do outro condomínio

## 6. Resumo da portaria — `fix(portaria): resumo recusa usuário sem condomínio`

- [ ] 6.1 `GET /portaria/resumo` recusa porteiro sem `condominio_id` com 403, antes da query
- [ ] 6.2 Teste: o 403 acontece mesmo existindo log com `condominio_id` nulo, e o porteiro do condomínio continua recebendo a contagem dele

## 7. Rotas exclusivas de admin — `test(tenant): papel sem a operação recebe 403 sem revelar se o id existe`

- [ ] 7.1 Testes de `GET /condominios/{id}/blocos` e `PATCH /admin/moradores/{id}/tipo`: gestor recebe 403 tanto para um id que existe quanto para um UUID aleatório

## 8. Documentação — `docs(rbac): registra 404 cross-tenant`

- [ ] 8.1 Atualizar `docs/domain/RBAC.md` com a ordem tenant-depois-papel, o 404 de morador e de QR, e o `valido: false` da validação. Sem tela nova: o contrato fica coberto pelos testes de integração, nos mesmos paths do Swagger

## Workflow follow-up

- Arquivar a change com `/opsx-archive` e marcar C4 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change tenant-isolation-hardening`.
