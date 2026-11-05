# Proposal

## Why

O QR ainda exige unidade de destino, aceita visitante sem CPF e aceita validade acima de 24 horas. A spec `visitantes` (D-12, D-13, D-14, D-21) já define o contrário: entrada geral do condomínio, unidade opcional, CPF obrigatório, uso único e janela de no máximo 24 horas. O admin, que a mesma spec autoriza a gerar QR, recebe 403.

## What Changes

- **BREAKING** `visitantes.cpf` passa a ser obrigatório no banco e no `POST /visitantes`. Ausente ou sem 11 dígitos → 422.
- **BREAKING** `acessos_qr.unidade_destino_id` passa a ser nulo. Omitir a unidade gera o QR mesmo assim, inclusive para morador e para quem não tem unidade.
- Unidade informada de outro condomínio continua 404.
- Janela `valido_ate - valido_de` acima de 24 horas → 422. Uso único já existe na validação; ganha teste.
- Admin passa a gerar QR. `require_residente` é renomeado para `require_autoriza_visita`.
- Formulário: CPF obrigatório, unidade opcional, janela acima de 24 horas bloqueada antes do envio.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. Os requisitos já estão na spec `visitantes` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `morador`, `gestor`, `sindico` e `admin` geram QR sem unidade. `porteiro` continua sem gerar. `admin` entra na geração.
- **Tenant isolation:** unidade informada segue no condomínio de quem gera, com 404 fora dele. Admin atravessa.
- **Redis:** sem mudança.
- **Migrations:** `005`. Sem seeder: `condora_mvp` e `condora_mvp_test` têm zero visitantes, então `cpf` nulo não existe para preencher.
- **Código:** model, schema, endpoint de QR, página de visitantes, `BUSINESS_RULES.md`.
