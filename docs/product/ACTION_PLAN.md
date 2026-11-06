# Plano de ação — MVP (Fase 1)

> **Status:** ATIVO · criado 2026-11-04  
> Base: decisões congeladas em [DECISIONS_PENDING.md](./DECISIONS_PENDING.md) (D-01…D-31), escopo em [SCOPE.md](./SCOPE.md) e [ROADMAP.md](./ROADMAP.md).  
> Regra de commits: [`.cursor/rules/small-commits.mdc`](../../.cursor/rules/small-commits.mdc).

## Como usar este plano

1. Pegar a **próxima change** da tabela (ordem importa — cada uma depende das anteriores).
2. `/opsx-propose <nome-da-change>` → revisar proposal/design/specs/tasks.
3. `/opsx-apply` → **um grupo de tasks = um commit**, verificado antes do próximo.
4. `/opsx-archive` → marcar a change como ✅ aqui.

Os commits listados em cada change são o **ponto de partida** para o `tasks.md`; ajustar no propose se necessário, mantendo-os pequenos.

## Diagnóstico (código × decisões)

| Decisão | Situação atual no código | Change |
|---------|--------------------------|--------|
| D-01 MVP = OpenSpec | Specs ainda excluem veículos e não têm `gestor` (`openspec/specs/project`) | C0 |
| D-30 só Alembic | `main.py` roda `Base.metadata.create_all` | C1 |
| Testes (Fase 1, item 12) | Só `tests/unit/test_qr_service.py` | C2 |
| D-03 papel `gestor` | `TIPOS_VALIDOS` = admin, sindico, porteiro, morador | C3 |
| D-11 cross-tenant 404 | Sem cobertura sistemática; checagens por endpoint | C4 |
| D-12/13/14/21 regras do QR | `unidade_destino_id` obrigatório; sem teto de 24h; CPF do visitante opcional | C5 |
| D-10 `public_id` | API expõe UUID interno em rotas e respostas | C6 |
| D-15 CPF mascarado | CPF completo nas listagens | C7 |
| D-16 audit admin | Não existe | C8 |
| D-20 rotas pt-BR | `/overview`, `/residents`, `/visitors`, `/vehicles`, `/access-control` | C9 |
| D-04 câmera QR | Validação por colar token | C10 |
| D-02 veículos + TAG | Model `Veiculo` existe; sem API e UI placeholder | C11 |
| D-23 retenção 6 meses | Sem rotina de expurgo | C12 |
| DoD do MVP | Checklist da seção 7 de `SCOPE.md` aberto | C13 |

## Sequência de changes

| # | Change (OpenSpec) | Decisões | Papéis | Migration | Status |
|---|-------------------|----------|--------|-----------|--------|
| C0 | `sync-specs-mvp-decisions` | D-01…D-23 | todos | não | ✅ |
| C1 | `alembic-only-migrations` | D-30, D-31 | — | sim (`000`) | ✅ |
| C2 | `backend-test-foundation` | Fase 1 #12 | — | não | ✅ |
| C3 | `add-gestor-role` | D-03 | gestor, sindico, admin | não | ✅ |
| C4 | `tenant-isolation-hardening` | D-11 | todos | não | ✅ |
| C5 | `qr-access-rules` | D-12, D-13, D-14, D-21 | morador, porteiro, gestor | sim (`005`) | ✅ |
| C6 | `public-id-external-identifiers` | D-10 (ADR 0001) | todos | sim (`006`) | ✅ |
| C7 | `cpf-masking` | D-15 | porteiro, gestor | não | ✅ |
| C8 | `admin-audit-log` | D-16 | admin | sim (`007`) | ✅ |
| C9 | `pt-br-routes` | D-20 | gestor, sindico | não | ✅ |
| C10 | `portaria-camera-qr` | D-04 | porteiro | não | ✅ |
| C11 | `veiculos-tag` | D-02 | gestor, morador, porteiro | não | ✅ |
| C12 | `logs-retention` | D-23 | — | não | ✅ |
| C13 | `mvp-readiness` | SCOPE §7 | todos | não | ✅ |

Princípio do roadmap: **segurança e isolamento antes de feature nova** — por isso C1–C8 vêm antes das telas novas (C9–C11).

---

## C0 — `sync-specs-mvp-decisions`

**Objetivo:** specs OpenSpec refletem as decisões congeladas antes de qualquer código (próximo passo #3 de `DECISIONS_PENDING.md`). Só specs/docs.

Commits (detalhe em `openspec/changes/sync-specs-mvp-decisions/tasks.md`):
1. `docs(openspec): propõe change sync-specs-mvp-decisions`
2. `docs(openspec): specs project e auth com gestor, veículos e rotas pt-BR`
3. `docs(openspec): specs tenancy e moradores com 404 cross-tenant e gestão por gestor`
4. `docs(openspec): specs visitantes e portaria com QR de entrada geral e câmera`
5. `docs(openspec): specs frontend pt-BR e nova capability data-protection`
6. `docs(openspec): config.yaml reflete papéis, escopo e débitos do MVP`
7. `docs(openspec): arquiva change sync-specs-mvp-decisions`

## C1 — `alembic-only-migrations`

**Objetivo:** banco só evolui via Alembic, inclusive local.

Commits (detalhe em `openspec/changes/alembic-only-migrations/tasks.md`):
1. `docs(openspec): propõe change alembic-only-migrations`
2. `build(db): migration 000 cria schema inicial antes da 001`
3. `refactor(backend): remove create_all do startup`
4. `build(docker): backend aplica alembic upgrade head ao subir`
5. `docs: README com fluxo de migration só por Alembic`
6. `docs(openspec): arquiva change alembic-only-migrations`

## C2 — `backend-test-foundation`

**Objetivo:** infraestrutura de testes de integração para as changes de segurança.

Commits (detalhe em `openspec/changes/backend-test-foundation/tasks.md`):
1. `docs(openspec): propõe change backend-test-foundation`
2. `test(backend): conftest com banco e Redis de teste isolados`
3. `test(backend): factories de condomínio, bloco, unidade e usuários`
4. `test(backend): cliente HTTP da API e login por papel`
5. `test(auth): login, refresh, logout e blacklist`
6. `docs: como rodar testes unitários e de integração`
7. `docs(openspec): arquiva change backend-test-foundation`

## C3 — `add-gestor-role`

**Objetivo:** papel `gestor` com mesmas permissões de `sindico` no MVP.

Sem migration: `moradores.tipo` é `String(20)` sem enum nem check.

Commits (detalhe em `openspec/changes/archive/2026-11-04-add-gestor-role/tasks.md`):
1. `docs(openspec): propõe change add-gestor-role`
2. `feat(auth): aceita papel gestor e rejeita tipo desconhecido`
3. `refactor(auth): renomeia require_sindico para require_gestao`
4. `feat(auth): gestor tem as mesmas permissões do síndico`
5. `feat(moradores): gestor e síndico criam e desativam usuários do condomínio`
6. `feat(portaria): gestor e síndico consultam acessos recentes`
7. `build(frontend): Vitest para testes unitários`
8. `feat(frontend): papel gestor em tipos, rotas e cadastro`
9. `docs(rbac): registra implementação do papel gestor`
10. `docs(openspec): arquiva change add-gestor-role`

Fora da change, no caminho: `chore(frontend): ignora cache incremental do tsc` e `fix(frontend): páginas provisórias de veículos e controle de acesso compilam` (`next build` falhava desde antes).

## C4 — `tenant-isolation-hardening`

**Objetivo:** recurso de outro condomínio responde 404, com o mesmo corpo de um id inexistente.

Commits (detalhe em `openspec/changes/archive/2026-11-04-tenant-isolation-hardening/tasks.md`):
1. `docs(openspec): propõe change tenant-isolation-hardening`
2. `refactor(tenant): helper get_in_tenant_or_404`
3. `fix(moradores): GET e PATCH por id respondem 404 cross-tenant`
4. `fix(visitantes): QR não cruza condomínio`
5. `fix(visitantes): validação não revela nem consome QR de outro condomínio`
6. `fix(portaria): resumo recusa usuário sem condomínio`
7. `test(tenant): papel sem a operação recebe 403 sem revelar se o id existe`
8. `docs(rbac): registra 404 cross-tenant`
9. `docs(openspec): arquiva change tenant-isolation-hardening`

Rotas exclusivas de admin não mudaram de código: o 403 da dependência já é igual para id existente e inexistente, e o grupo 7 trava isso com teste.

A listagem "morador só vê quem cadastrou ou autorizou" ficou para a change `visitante-registrado-por` (migration `004`, coluna nula, sem seeder: não havia visitante no banco e autor antigo não dá para inventar).

## C5 — `qr-access-rules`

**Objetivo:** QR libera entrada geral; unidade opcional; uso único; TTL ≤ 24h; CPF do visitante obrigatório.

Sem seeder: `condora_mvp` e `condora_mvp_test` tinham zero visitantes, então `cpf NOT NULL` não precisou de backfill.

Commits (detalhe em `openspec/changes/archive/2026-11-05-qr-access-rules/tasks.md`):
1. `docs(openspec): propõe change qr-access-rules`
2. `build(db): migration 005 torna unidade do QR opcional e cpf do visitante obrigatório`
3. `refactor(visitantes): renomeia require_residente para require_autoriza_visita`
4. `feat(visitantes): CPF obrigatório no cadastro`
5. `feat(visitantes): unidade de destino opcional e admin gera QR`
6. `feat(visitantes): limita validade do QR a 24h`
7. `feat(frontend): CPF obrigatório e unidade opcional no QR`
8. `docs: regras de QR alinhadas ao código`
9. `docs(openspec): arquiva change qr-access-rules`

Antes da C5, a change `visitante-registrado-por` (migration `004`) fez o morador listar só quem cadastrou ou autorizou. Também sem seeder.

## C6 — `public-id-external-identifiers`

**Objetivo:** API não expõe PK interna (ADR 0001).

Uma migration só (`006`): as oito tabelas expostas ganham `public_id`. Sem seeder; `gen_random_uuid()` preenche linha que já exista e o default sai no fim. O `sub` do JWT continua sendo a PK interna.

Commits (detalhe em `openspec/changes/archive/2026-11-05-public-id-external-identifiers/tasks.md`):
1. `docs(openspec): propõe change public-id-external-identifiers`
2. `build(db): migration 006 adiciona public_id nas tabelas expostas`
3. `feat(moradores): rotas e respostas usam public_id`
4. `feat(visitantes): rotas e respostas usam public_id`
5. `feat(condominios): rotas e respostas usam public_id`
6. `test(backend): respostas não contêm PK interna`
7. `feat(frontend): types e telas usam public_id`
8. `docs: ADR 0001 marcada como implementada`
9. `docs(openspec): arquiva change public-id-external-identifiers`

## C7 — `cpf-masking`

**Objetivo:** CPF mascarado (`***.***.***-XX`) em listagens e na validação do QR.

Sem migration. `/me`, o cadastro e o perfil por id continuam com o CPF completo. As telas só mostram o campo da API.

Commits (detalhe em `openspec/changes/archive/2026-11-05-cpf-masking/tasks.md`):
1. `docs(openspec): propõe change cpf-masking`
2. `feat(backend): mask_cpf`
3. `feat(moradores): listagem retorna CPF mascarado`
4. `feat(visitantes): listagem e validação de QR mascaram CPF`
5. `test(backend): nenhuma listagem retorna CPF completo`
6. `docs(rbac): registra máscara de CPF nas listagens`
7. `docs(openspec): arquiva change cpf-masking`

## C8 — `admin-audit-log`

**Objetivo:** ações do `admin` sobre dado de condomínio ficam registradas, sem PII.

Sem seeder. Não há endpoint para ler o log.

Commits (detalhe em `openspec/changes/archive/2026-11-05-admin-audit-log/tasks.md`):
1. `docs(openspec): propõe change admin-audit-log`
2. `build(db): migration 007 cria audit_logs`
3. `feat(backend): registra ação de admin sem PII`
4. `feat(admin): ações de bypass geram audit log`
5. `test(admin): ação de admin gera audit log sem PII`
6. `docs(rbac): registra audit log do admin`
7. `docs(openspec): arquiva change admin-audit-log`

## C9 — `pt-br-routes`

**Objetivo:** rotas do painel em pt-BR (ver `docs/ux/NAVIGATION.md`). Só renomear — sem mudança de comportamento. As cinco URLs antigas redirecionam de forma permanente.

Commits (detalhe em `openspec/changes/archive/2026-11-05-pt-br-routes/tasks.md`):
1. `docs(openspec): propõe change pt-br-routes`
2. `refactor(frontend): /overview vira /painel`
3. `refactor(frontend): home e menu usam /painel`
4. `refactor(frontend): /residents vira /moradores`
5. `refactor(frontend): /visitors vira /visitantes`
6. `refactor(frontend): /vehicles vira /veiculos e /access-control vira /acessos`
7. `feat(frontend): rotas antigas redirecionam para o pt-BR`
8. `docs(ux): navegação pt-BR está no ar`
9. `docs(openspec): arquiva change pt-br-routes`

## C10 — `portaria-camera-qr`

**Objetivo:** porteiro valida QR pela câmera (fallback: colar token). A API não muda.

Commits (detalhe em `openspec/changes/archive/2026-11-05-portaria-camera-qr/tasks.md`):
1. `docs(openspec): propõe change portaria-camera-qr`
2. `build(frontend): adiciona html5-qrcode`
3. `feat(portaria): componente QrScanner com permissão de câmera`
4. `feat(portaria): /portaria/validar usa scanner com fallback manual`
5. `feat(portaria): feedback de válido, usado e expirado`
6. `docs(ux): portaria valida QR pela câmera`
7. `docs(openspec): arquiva change portaria-camera-qr`

## C11 — `veiculos-tag`

**Objetivo:** CRUD de veículos + TAG por unidade (API + UI). Sem migration: `tag_rfid` e `public_id` já existiam, e o condomínio é o do morador dono.

Commits (detalhe em `openspec/changes/archive/2026-11-06-veiculos-tag/tasks.md`):
1. `docs(openspec): propõe change veiculos-tag`
2. `feat(veiculos): lista e cria veículo por public_id`
3. `feat(veiculos): edita e desativa veículo`
4. `feat(frontend): types e service de veículos`
5. `feat(frontend): página /veiculos lista e cadastra`
6. `docs(domain): veículos entram no dicionário`
7. `docs(openspec): arquiva change veiculos-tag`

## C12 — `logs-retention`

**Objetivo:** logs de acesso com mais de 6 meses são expurgados. O instante exato fica. `audit_logs` não entra. Sem migration.

Commits (detalhe em `openspec/changes/archive/2026-11-06-logs-retention/tasks.md`):
1. `docs(openspec): propõe change logs-retention`
2. `feat(backend): expurga logs_acesso com mais de 6 meses`
3. `test(backend): expurgo mantém logs recentes`
4. `chore(scripts): expurgo local de logs de acesso`
5. `docs(security): retenção de logs é 6 meses`
6. `docs(openspec): arquiva change logs-retention`

## C13 — `mvp-readiness`

**Objetivo:** fechar a definição de pronto do MVP. Checklist da seção 7 de `SCOPE.md` marcado. Fase 1 concluída.

Commits (detalhe em `openspec/changes/archive/2026-11-06-mvp-readiness/tasks.md`):
1. `docs(openspec): propõe change mvp-readiness`
2. `test(portaria): smoke do fluxo feliz até validar o QR`
3. `chore(backend): logs não levam CPF, senha nem token`
4. `docs(readme): alinha o README ao Condora e ao MVP`
5. `docs(product): marca o checklist do MVP e conclui a Fase 1`
6. `docs(openspec): arquiva change mvp-readiness`

---

## Fora deste plano

Fase 2 e 3 do [ROADMAP.md](./ROADMAP.md). Entram só depois do C13, cada uma com sua change (e ADR se tocar PII, hardware ou modelo de tenant).
