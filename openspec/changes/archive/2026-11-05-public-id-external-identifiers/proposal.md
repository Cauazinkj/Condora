# Proposal

## Why

A API devolve a chave primária (`id`) em rotas e JSON. A spec `data-protection` (D-10, ADR 0001) pede um `public_id` opaco, diferente da PK, e 404 quando a rota recebe a PK interna. O QR já segue essa ideia com `token_acesso`. O resto da API ainda não.

## What Changes

- **BREAKING** `condominios`, `blocos`, `unidades`, `moradores`, `visitantes`, `veiculos`, `acessos_qr` e `logs_acesso` ganham `public_id` (UUID v4, único, diferente da PK).
- **BREAKING** Respostas trocam `id` por `public_id`. Referências expostas (`unidade_id`, `condominio_id`, `bloco_id`, `visitante_id`, `unidade_destino_id`) passam a carregar o `public_id` do recurso, com o nome `*_public_id`.
- Rotas com `{id}` passam a buscar por `public_id`. A PK interna na rota responde 404, com o mesmo corpo de um id inexistente.
- O `sub` do JWT continua sendo a PK interna. Não é corpo de recurso.
- Frontend passa a usar `public_id` nos types, services e telas.

## Capabilities

### New Capabilities

_Nenhuma._

### Modified Capabilities

_Nenhuma no texto. O requisito já está em `data-protection` (`skip_specs: true`)._

## Impact

- **Papéis afetados:** todos os que leem ou gravam recurso por id.
- **Tenant isolation:** a checagem de condomínio continua na PK interna, depois de achar o recurso pelo `public_id`.
- **Redis:** sem mudança.
- **Migrations:** `006`, com `gen_random_uuid()` na coluna nova. Sem seeder: a própria migration preenche linha existente, e os bancos locais estão vazios.
- **Código:** models, schemas, endpoints de moradores, visitantes, condomínios, portaria e admin; testes; types do frontend.
