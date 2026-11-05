# Design

## Context

Ver proposal.md — Why. `validar_qr` já recusa token usado e expirado e já aceita acesso sem unidade no retorno. Quem impede o QR sem unidade é o schema, a coluna `NOT NULL` e o `POST` que força a unidade do morador.

## Goals / Non-Goals

**Goals:**

- Gerar QR sem unidade, com teto de 24 horas e CPF de 11 dígitos.
- Admin gera QR. Porteiro continua em 403.

**Non-Goals:**

- Máscara de CPF (C7).
- Câmera (C10).
- Algoritmo de dígito verificador do CPF. A spec pede 11 dígitos.

## Decisions

1. **Uma migration `005`.** `unidade_destino_id` nulo e `cpf` `NOT NULL`. Sem `UPDATE` inventando CPF: os dois bancos locais estão com zero visitantes. Se algum ambiente tiver CPF nulo, o `ALTER` falha e precisa de decisão humana, em vez de gravar `00000000000`.
2. **`require_autoriza_visita` substitui `require_residente` num commit só de nome.** O commit seguinte inclui `admin`.
3. **Unidade omitida vira `NULL`.** Unidade informada é conferida: admin exige que exista; os demais exigem o próprio condomínio, senão 404 "Unidade não encontrada". Morador deixa de ter a unidade forçada.
4. **24 horas no endpoint, com `HTTPException` 422.** `valido_ate - valido_de > 24h`. Igual a 24h passa. Comparação só com datetimes conscientes de fuso.
5. **Uso único não muda de código.** O teste cobre a segunda validação (`valido: false`, motivo de já utilizado) e o QR expirado, que não pode ser marcado como usado.

## Risks / Trade-offs

- [Cliente que sempre manda unidade] → continua válido. Só quem omitia CPF ou estourava 24h passa a receber 422.
- [Ambiente com visitante sem CPF] → `alembic upgrade` para no `NOT NULL`. Não há seeder.

## Migration Plan

`alembic upgrade head`. Downgrade volta `cpf` a nulo e `unidade_destino_id` a obrigatório; o downgrade falha se já existir QR sem unidade.

## Open Questions

_Nenhuma._
