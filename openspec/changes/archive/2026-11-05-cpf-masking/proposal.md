# Proposal

## Why

Listagens e a validação do QR devolvem o CPF inteiro. A spec `data-protection` (D-15) manda a forma `***.***.***-XX`, só com os dois últimos dígitos, nessas respostas e nas telas que as mostram.

## What Changes

- **BREAKING** `GET /moradores` e `GET /visitantes` passam a devolver o CPF mascarado.
- **BREAKING** `POST /visitantes/validar-qr` mascara o CPF do visitante.
- Cadastro, `/me` e leitura de um morador por id continuam com o CPF completo: não são listagem.
- As telas só exibem o campo que a API manda, então não mudam de código.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O requisito já está em `data-protection` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** quem lista moradores ou visitantes e o porteiro na validação do QR.
- **Tenant isolation:** sem mudança.
- **Redis e migrations:** nenhuma.
- **Código:** `mask_cpf`, listagens de moradores e visitantes, resposta da validação do QR, testes.
