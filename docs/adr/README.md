# Architecture Decision Records (ADR)

Registros curtos de decisões que afetam segurança, dados ou arquitetura.

| ADR | Título | Status |
|-----|--------|--------|
| [0001](./0001-uuid-and-external-identifiers.md) | Identificadores internos vs externos | Proposto |
| [0002](./0002-httpOnly-cookies-jwt.md) | Sessão via cookies HttpOnly + JWT | Aceito (código atual) |
| [0003](./0003-tenant-isolation-column.md) | Multi-tenant por coluna `condominio_id` | Aceito (código atual) |
| [0004](./0004-soft-delete-and-pii.md) | Soft delete e tratamento de PII | Proposto |

## Como escrever um ADR novo

1. Copie o formato: Contexto → Decisão → Consequências → Alternativas
2. Numere sequencialmente
3. Se tocar PII, IDs ou tenant, referencie em `SECURITY.md` e `DECISIONS_PENDING.md`
