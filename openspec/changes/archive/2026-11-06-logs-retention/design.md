# Design

## Context

Ver proposal.md — Why. `logs_acesso.data_hora` já é `timestamptz` indexado. `audit_logs` é outra tabela. Não existe job nem endpoint de expurgo.

## Goals / Non-Goals

**Goals:**

- Apagar só o log de acesso que já passou de 6 meses, e deixar o restante.

**Non-Goals:**

- Endpoint HTTP, tela ou papel novo.
- Apagar `audit_logs`, visitantes ou moradores.
- Migration. O índice de `data_hora` já existe.
- Registrar a tarefa no Agendador do Windows desta máquina.

## Decisions

1. **Corte em meses de calendário, estrito.** `limite_retencao(agora)` recua 6 meses e, se o dia não existir (31 de março → 30 de setembro), usa o último dia do mês. Sai a linha com `data_hora` **anterior** a esse instante. O instante exato fica. Alternativa descartada: 180 dias — a spec fala em meses.
2. **A função recebe a sessão e o relógio.** O teste passa um `agora` fixo. O comando `python -m app.retention` usa o relógio UTC e faz commit. Não imprime placa, CPF nem o conteúdo da linha — só a quantidade apagada.
3. **O script só chama o comando.** `scripts/expurgar-logs.ps1` roda `docker compose run --rm backend python -m app.retention`. O comentário no script mostra o `schtasks` diário; não cria a tarefa.

## Risks / Trade-offs

- [Expurgo físico não volta] → é o que a spec pede. `audit_logs` continua.
- [O comando enxerga todos os condomínios] → retenção não é filtro de tenant. Quem roda precisa do Docker e do `.env` local.

## Migration Plan

Nenhuma.

## Open Questions

_Nenhuma._
