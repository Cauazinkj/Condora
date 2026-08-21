# ADR 0004 — Soft delete e tratamento de PII

- **Status:** Proposto
- **Data:** 2026-08-21
- **Decisões relacionadas:** D-15, D-23, SECURITY.md §3

## Contexto

Moradores possuem CPF, e-mail, telefone. Visitantes podem ter CPF. Logs guardam histórico de presença. Apagar fisicamente cedo demais quebra auditoria; guardar para sempre aumenta superfície de vazamento e conflito com LGPD.

## Decisão (proposta)

1. **Soft delete** de moradores (`ativo=false`) — mantido.
2. Morador inativo **não autentica**.
3. QRs ativos de autorizador desativado devem ser **invalidáveis** (regra a implementar no review).
4. **Mascarar CPF** em listagens; CPF completo só em telas/endpoints com necessidade e papel adequado.
5. Definir **retenção** de `logs_acesso` e visitantes ociosos (D-23) antes de produção com dados reais.
6. Não logar PII em application logs.

## Consequências

- Auditoria preservada
- Exige jobs de retenção / anonimização depois
- UI e schemas precisam de campos mascarados vs completos

## Alternativas

- Hard delete imediato — perde trilha forense
- Criptografia de CPF em repouso já no MVP — desejável, mas custo; candidata P2
