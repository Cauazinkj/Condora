# Design

## Context

Ver proposal.md — Why. As FKs no banco continuam na PK. Só a borda HTTP muda.

## Goals / Non-Goals

**Goals:**

- Nenhuma resposta de recurso traz a PK interna.
- PK interna na rota não se distingue de um UUID que não existe.

**Non-Goals:**

- Trocar o `sub` do JWT.
- Máscara de CPF (C7).
- `public_id` em tabela que a API não devolve (`alembic_version`).

## Decisions

1. **Uma migration `006` para as oito tabelas expostas.** O plano sugeria um commit por entidade; oito revisions iguais não isolam risco. Os commits de comportamento continuam separados: moradores, visitantes, condomínios e portaria.
2. **`public_id` nasce com `gen_random_uuid()` e o default sai no fim da migration.** Linha antiga, se houver, ganha um UUID novo, não uma cópia da PK. O model gera o valor no Python (`uuid4`) nos inserts seguintes.
3. **JSON usa o nome `public_id`.** Campo `id` sai da resposta. FK exposta vira `unidade_public_id`, `condominio_public_id`, `bloco_public_id`, `visitante_public_id`, `unidade_destino_public_id`. O valor é o `public_id` do outro recurso. A coluna interna não aparece.
4. **Lookup só por `public_id`.** `GET /moradores/{pk}` não acha linha e cai no 404 que a C4 já iguala ao id inexistente.
5. **Resposta de morador é montada na mão.** `unidade_public_id` não é coluna de `moradores`; `from_attributes` não resolve sem lazy load, que quebra a sessão async.

## Risks / Trade-offs

- [Cliente antigo manda a PK] → 404 ou 422 de campo desconhecido. O frontend deste repositório muda no mesmo ciclo.
- [Esquecer um `id` aninhado] → o teste de contrato percorre as chaves `id`, `unidade_id`, `condominio_id`, `bloco_id`, `visitante_id` e `unidade_destino_id` e falha se aparecerem.

## Migration Plan

`alembic upgrade head`. Downgrade remove índice e coluna. Nenhum seeder à parte.

## Open Questions

_Nenhuma._
