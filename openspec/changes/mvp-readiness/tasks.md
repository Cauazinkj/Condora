# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q -p no:cacheprovider`.

## 1. Artefatos da change — `docs(openspec): propõe change mvp-readiness`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate mvp-readiness --strict` sem erros

## 2. Smoke — `test(portaria): smoke do fluxo feliz até validar o QR`

- [x] 2.1 Morador cria visitante, gera QR e o porteiro do mesmo condomínio valida. A validação responde em menos de 5 s, o CPF sai mascarado e o log fica `permitido`

## 3. Logs — `chore(backend): logs não levam CPF, senha nem token`

- [x] 3.1 Filtro no logger raiz. Teste unitário: uma linha com senha, CPF e JWT sai sem esses valores

## 4. README — `docs(readme): alinha o README ao Condora e ao MVP`

- [ ] 4.1 Nome Condora, Fase 1 como o MVP no código, login por cookie e veículos fora da Fase 2

## 5. Pronto — `docs(product): marca o checklist do MVP e conclui a Fase 1`

- [ ] 5.1 Seção 7 de `SCOPE.md` marcada. `ROADMAP.md` deixa a Fase 1 concluída

## Workflow follow-up

- Arquivar a change e marcar C13 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change mvp-readiness`.
