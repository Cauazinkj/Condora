# Condora — Documentação de Engenharia

> **Status:** Fase 0 (fundação). Artefatos em rascunho para review. Nenhuma decisão aqui trava implementação até o review formal.

Esta pasta é a **fonte de verdade de produto, domínio, dados, UX e segurança**. O comportamento implementável continua em [`openspec/specs/`](../openspec/specs/).

## Como usar

| Momento | Onde ir |
|---------|---------|
| Entender o produto inteiro | [product/SCOPE.md](./product/SCOPE.md) |
| Ver fases até MVP e além | [product/ROADMAP.md](./product/ROADMAP.md) |
| Segurança / LGPD / IDs | [product/SECURITY.md](./product/SECURITY.md) |
| Regras de negócio | [domain/BUSINESS_RULES.md](./domain/BUSINESS_RULES.md) |
| Papéis e permissões | [domain/RBAC.md](./domain/RBAC.md) |
| Glossário | [domain/GLOSSARY.md](./domain/GLOSSARY.md) |
| Modelo de dados | [data/schema.dbml](./data/schema.dbml) · [data/ERD (Mermaid)](./data/schema.mermaid.md) |
| Navegação e fluxos | [ux/NAVIGATION.md](./ux/NAVIGATION.md) · [ux/USER_FLOWS.md](./ux/USER_FLOWS.md) |
| Decisões arquiteturais | [adr/](./adr/) |
| Itens abertos para review | [product/DECISIONS_PENDING.md](./product/DECISIONS_PENDING.md) |

## Relação com OpenSpec

```
docs/          →  por quê, o quê, restrições, decisões
openspec/      →  comportamento SHALL (Requirement + Scenario)
código         →  implementação de uma change OpenSpec
```

Fluxo de feature depois da Fase 0:

1. Alinhar regra em `docs/domain` (se nova)
2. `/opsx-propose` → proposal + design + delta specs + tasks
3. `/opsx-apply` → código
4. `/opsx-sync` → merge nas specs principais
5. `/opsx-archive` → fechar a change

## Próximo passo combinado

1. ~~Materializar Fase 0~~ (esta pasta)
2. **Review de decisões** — o que fica, o que muda, o que é falha/vulnerabilidade
3. Congelar MVP oficial em `SCOPE.md`
4. Só então priorizar implementação
