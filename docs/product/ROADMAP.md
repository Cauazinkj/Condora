# Roadmap — Condora

> **Status:** DRAFT · Fase 0  
> Datas são relativas (sem calendário rígido). Congelar após review de escopo.

## Visão das fases

```
Fase 0          Fase 1 (MVP)         Fase 2              Fase 3
Documentação →  Portaria digital  →  Operação rica   →  Plataforma SaaS
Segurança       + RBAC + tenant      Mobile / RFID       Financeiro /
ADRs            + QR + logs          Notificações        Hardware / facial
```

---

## Fase 0 — Fundação de engenharia (atual)

**Objetivo:** decidir antes de codar (ou re-codar) o que importa.

| Entrega | Artefato |
|---------|----------|
| Escopo e visão | `docs/product/SCOPE.md` |
| Roadmap | este arquivo |
| Segurança / LGPD / IDs | `docs/product/SECURITY.md` |
| Regras + RBAC + glossário | `docs/domain/*` |
| ERD DBML + Mermaid | `docs/data/*` |
| Navegação e fluxos | `docs/ux/*` |
| ADRs | `docs/adr/*` |
| Backlog de decisões | `docs/product/DECISIONS_PENDING.md` |

**Definição de pronto:** review concluído; MVP oficial congelado; decisões de segurança aceitas ou rejeitadas com ADR.

---

## Fase 1 — MVP (candidato)

**Objetivo:** um condomínio opera portaria digital com QR de forma segura.

### Inclui

1. Auth completa (cookies, refresh, logout, rate limit)
2. RBAC e redirecionamento por papel no front (rotas pt-BR)
3. Tenant isolation testado (incluindo logs); cross-tenant → 404
4. Hierarquia condomínio / bloco / unidade
5. Moradores/usuários (CRUD + soft delete); **gestor/síndico** administram o tenant
6. Visitantes + QR de **entrada geral** (uso único, TTL ≤ 24h, CPF obrigatório, unidade opcional)
7. Portaria: resumo, validar **com câmera**, acessos, cadastrar visitante
8. Veículos + TAG (API + UI)
9. Hardening: `public_id`/tokens, CPF mascarado, audit de admin, cross-tenant 404
10. Papel `gestor` + `sindico` (MVP permissões iguais)
11. Alembic sempre; ambiente local (D-30/D-31)
12. Testes: isolamento tenant, auth, QR, smoke portaria

### Não inclui

Financeiro, mobile, push, facial, hardware de cancelas, modo suporte formal.

**Definição de pronto:** checklist da seção 7 de `SCOPE.md` verde + OpenSpec sync.

---

## Fase 2 — Operação

| Item | Valor |
|------|--------|
| Veículos + TAG RFID (API + UI) | Acesso veicular rastreável |
| Fotos de morador/visitante | Identificação visual na portaria |
| Notificações (e-mail/push) | “Visitante chegou” |
| App mobile (Expo) | Morador gera QR no celular |
| Câmera QR na portaria | Menos digitação / cola de token |
| Observabilidade | Logs estruturados, alertas, métricas |

---

## Fase 3 — Plataforma

| Item | Valor |
|------|--------|
| Financeiro (boletos, inadimplência) | Gestão além da portaria |
| Reserva de áreas comuns | Operação do condomínio |
| Integração hardware (Intelbras, Hikvision) | Cancelas / leitores reais |
| Reconhecimento facial | Acesso biométrico (alto risco LGPD) |
| Multi-tenant admin SaaS | Onboarding self-service de condomínios |
| Planos / billing da plataforma | Monetização |

---

## Princípio de priorização

1. **Segurança e isolamento** antes de feature nova  
2. **Fluxo porteiro** (tempo e clareza) antes de polish de marketing  
3. **OpenSpec change** por fatia — nunca “big bang”  
4. Features Fase 2+ só entram com ADR se tocarem PII, hardware ou novo tenant model  
