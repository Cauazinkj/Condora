# Proposal

## Why

`logs_acesso` guarda histórico de presença e não tem prazo. A spec `data-protection` (D-23) manda reter 6 meses e apagar o que passar disso.

## What Changes

- Um comando apaga linhas de `logs_acesso` com `data_hora` anterior a 6 meses.
- Log mais novo, e o que cai exatamente no limite, permanecem.
- `audit_logs` não entra nesse expurgo.
- Um script local dispara o comando. Não há endpoint nem tela.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O requisito "Access log retention" já está na spec `data-protection` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** nenhum. O comando roda com a credencial do banco, não com um usuário logado.
- **Tenant isolation:** o expurgo vale para todos os condomínios. Não filtra `condominio_id`.
- **Redis, migrations:** nenhum.
- **Código:** função e módulo executável no backend, teste e `scripts/expurgar-logs.ps1`.
