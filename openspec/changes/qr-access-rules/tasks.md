# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q`. Frontend: `docker compose run --rm --no-deps frontend npm test` e `npm run type-check`.

## 1. Artefatos da change — `docs(openspec): propõe change qr-access-rules`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate qr-access-rules --strict` sem erros

## 2. Migration — `build(db): migration 005 torna unidade do QR opcional e cpf do visitante obrigatório`

- [x] 2.1 `unidade_destino_id` nulo e `cpf` `NOT NULL`, sem backfill; a cadeia do Alembic inclui `005`

## 3. Rename — `refactor(visitantes): renomeia require_residente para require_autoriza_visita`

- [x] 3.1 Renomear a dependência e o uso, sem mudar quem pode gerar QR

## 4. CPF — `feat(visitantes): CPF obrigatório no cadastro`

- [x] 4.1 `VisitanteCreate` exige 11 dígitos (pontuação é removida). Teste: sem CPF e com tamanho errado → 422; com máscara → 201

## 5. Unidade e admin — `feat(visitantes): unidade de destino opcional e admin gera QR`

- [ ] 5.1 Omitir unidade grava `NULL`, inclusive para morador e para gestor sem unidade. Unidade de outro condomínio continua 404. Admin gera QR
- [ ] 5.2 Testes desses casos

## 6. Janela de 24h — `feat(visitantes): limita validade do QR a 24h`

- [ ] 6.1 Acima de 24 horas → 422; 24 horas exatas → 201
- [ ] 6.2 Testes de uso único e de QR expirado (o expirado não é marcado como usado)

## 7. Frontend — `feat(frontend): CPF obrigatório e unidade opcional no QR`

- [ ] 7.1 Formulário exige CPF, unidade deixa de ser obrigatória e janela acima de 24 horas não é enviada. `npm test` e `type-check`

## 8. Documentação — `docs: regras de QR alinhadas ao código`

- [ ] 8.1 Atualizar `docs/domain/BUSINESS_RULES.md` (admin gera QR) e a pendência do `RBAC.md`

## Workflow follow-up

- Arquivar a change e marcar C5 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change qr-access-rules`.
