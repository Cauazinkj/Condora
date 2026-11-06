# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q -p no:cacheprovider`.

## 1. Artefatos da change — `docs(openspec): propõe change logs-retention`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate logs-retention --strict` sem erros

## 2. Comando — `feat(backend): expurga logs_acesso com mais de 6 meses`

- [x] 2.1 `python -m app.retention` apaga `data_hora` anterior ao corte. Teste unitário do corte: 6 meses de calendário, dia inexistente e instante exato fora do corte

## 3. Teste de integração — `test(backend): expurgo mantém logs recentes`

- [x] 3.1 Log anterior ao corte some; o do instante exato e o recente ficam. `audit_logs` não é apagado

## 4. Script — `chore(scripts): expurgo local de logs de acesso`

- [ ] 4.1 `scripts/expurgar-logs.ps1` chama o comando no container. O comentário mostra o agendamento diário, sem criar a tarefa

## 5. Documentação — `docs(security): retenção de logs é 6 meses`

- [ ] 5.1 `docs/product/SECURITY.md` registra o prazo e que `audit_logs` fica de fora

## Workflow follow-up

- Arquivar a change e marcar C12 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change logs-retention`.
