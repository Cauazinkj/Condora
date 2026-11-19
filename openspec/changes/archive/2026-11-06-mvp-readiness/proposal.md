# Proposal

## Why

O plano C0–C12 entregou o MVP, mas a definição de pronto da seção 7 de `SCOPE.md` ainda está aberta: falta o smoke do fluxo da portaria, uma garantia de que log de aplicação não leva segredo, e o README e o roadmap ainda falam de review.

## What Changes

- Um teste percorre criar visitante, gerar QR e validar na portaria em menos de 5 segundos.
- Um filtro tira CPF, senha e JWT de qualquer linha de log antes de ela sair.
- O README passa a descrever o Condora e o MVP que está no código.
- O checklist da seção 7 fica marcado e a Fase 1 do roadmap deixa de ser candidata.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O smoke cobre requisitos já em `visitantes` e `portaria`. O filtro cobre "No sensitive data in application logs" em `data-protection` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** o smoke usa `morador` e `porteiro`. O filtro vale para qualquer log.
- **Tenant isolation:** nenhum comportamento novo. O porteiro valida no próprio condomínio.
- **Redis, migrations:** nenhum.
- **Código:** teste de integração, filtro de log no startup, README, `SCOPE.md` e `ROADMAP.md`.
