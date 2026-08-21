# ADR 0003 — Multi-tenant por coluna `condominio_id`

- **Status:** Aceito (implementado)
- **Data:** 2026-08-21

## Contexto

Condora é SaaS: vários condomínios na mesma aplicação. Vazamento cross-tenant é o pior incidente de produto.

## Decisão

- Isolamento **shared database, shared schema**, coluna `condominio_id` nas tabelas de negócio
- Índice em `condominio_id`
- `admin` bypass explícito; demais papéis sempre filtrados
- `condominio_id` embutido no JWT para contexto, **sem** substituir o filtro na query

## Consequências

- Simples de operar no MVP
- Risco: esquecer o filtro em um endpoint → IDOR (mitigar com deps centrais + testes)
- Escala futura pode exigir schema-per-tenant ou DB-per-tenant (não agora)

## Alternativas

- Schema por condomínio — isolamento forte, ops pesada
- DB por cliente — enterprise only
