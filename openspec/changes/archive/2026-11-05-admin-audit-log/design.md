# Design

## Context

Ver proposal.md — Why. O bypass do admin já existe nas listagens e nos `{public_id}`. Falta o rastro.

## Goals / Non-Goals

**Goals:**

- Uma ação de admin sobre dado de condomínio vira uma linha, sem PII.

**Non-Goals:**

- API para consultar o log.
- Audit de gestor no próprio condomínio.
- Impersonate de suporte (fora do MVP, D-16).

## Decisions

1. **Colunas fechadas, sem texto livre.** `ator_id`, `acao`, `condominio_id`, `recurso_public_id`, `created_at`. Sem nome, CPF, e-mail, senha ou token. Assim o teste olha a linha inteira e não acha PII.
2. **`registrar_acao_admin` não faz nada se o ator não é admin.** Os handlers chamam no sucesso. Uma lista vira uma linha, não uma por item. Lista de todos os condomínios grava `condominio_id` nulo.
3. **Mesma transação do request.** O `get_db` dá commit no fim. Se a ação falha antes, não há log.

## Risks / Trade-offs

- [Lista geral sem condomínio alvo] → a linha existe com `acao` e ator; o condomínio fica nulo de propósito.
- [Log cresce com toda leitura de admin] → é o que a spec pede. Retenção entra na C12.

## Migration Plan

`alembic upgrade head` cria `audit_logs`. Downgrade derruba a tabela. Sem dado antigo para preencher.

## Open Questions

_Nenhuma._
