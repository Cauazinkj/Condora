# Proposal

## Why

`/portaria/validar` só aceita colar o token. A spec `portaria` (D-04) pede leitura pela câmera do aparelho, com o campo manual como reserva quando a câmera não puder ser usada.

## What Changes

- A página abre a câmera e envia o `token_acesso` lido para o mesmo `POST /api/v1/visitantes/validar-qr`.
- O campo de colar o token permanece, também para leitor USB.
- O resultado distingue acesso permitido, QR já usado e QR expirado.
- A API não muda.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O requisito "Camera QR validation" já está na spec `portaria` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** `porteiro`.
- **Tenant isolation:** nenhum. Continua o endpoint atual, já filtrado pelo condomínio do porteiro.
- **Redis, migrations:** nenhum.
- **Código:** dependência de leitura de QR no frontend, componente de câmera e a página `/portaria/validar`.
