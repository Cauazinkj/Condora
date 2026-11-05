# Design

## Context

Ver proposal.md — Why. O CPF completo continua no banco. A máscara é só na borda HTTP das listagens e da validação.

## Goals / Non-Goals

**Goals:**

- Nenhuma listagem nem a validação do QR devolvem 11 dígitos seguidos de CPF.

**Non-Goals:**

- Mascarar `/me`, o cadastro e o `GET /moradores/{public_id}`.
- Mascarar o CPF dentro do banco ou no log.
- Tela nova: a lista já renderiza `cpf`.

## Decisions

1. **`mask_cpf` em `app/core/cpf.py`.** Fica `***.***.***-` mais os dois últimos dígitos. Pontuação no valor armazenado é ignorada na hora de achar esses dígitos.
2. **A listagem chama a máscara; o detalhe não.** `resposta_morador` ganha `mascarar_cpf`, ligado só no `GET /moradores`. Visitantes montam `VisitanteResponse` na listagem com o CPF mascarado. O `from_attributes` do cadastro e do QR gerado continua com o CPF completo.
3. **A validação mascara no service**, no dict do visitante, antes do schema. Token inválido não traz CPF.

## Risks / Trade-offs

- [Gestor abre o perfil de um morador e vê o CPF inteiro] → a spec pede máscara na listagem, não no detalhe. O teste deixa essa diferença explícita.

## Migration Plan

Nenhuma.

## Open Questions

_Nenhuma._
