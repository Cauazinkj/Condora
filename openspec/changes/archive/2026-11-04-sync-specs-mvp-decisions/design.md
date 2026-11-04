# Design

## Context

Change só de specs (ver proposal.md — Why). Fontes de verdade usadas para escrever as deltas: `docs/product/DECISIONS_PENDING.md` (D-01…D-31), `docs/domain/RBAC.md` (matriz congelada) e `docs/ux/NAVIGATION.md` (rotas pt-BR). Quando as três divergiam da spec atual, a spec foi ajustada a elas.

## Goals / Non-Goals

**Goals:**
- Specs principais passam a descrever o MVP congelado, para servir de contrato às changes C1–C13 de `docs/product/ACTION_PLAN.md`.
- Toda divergência spec × código criada aqui tem uma change dona no plano.

**Non-Goals:**
- Alterar código, migrations ou docs fora de `openspec/`.
- Especificar veículos em detalhe: o escopo entra em `project`, mas os requisitos de API/UI ficam para a change `veiculos-tag` (C11).
- Encurtar requisitos longos já existentes que não são tocados por esta change.

## Decisions

1. **`gestor` não exige unidade.** Assim como o porteiro, `gestor` é criado com `condominio_id` explícito e sem `unidade_id` (pode ser uma administradora externa). `sindico` continua resolvendo o tenant pela unidade, como hoje. Alternativa descartada: exigir unidade do gestor — impediria gestor que não mora no condomínio.
2. **Gestor/síndico criam usuários só no próprio tenant**, ignorando `condominio_id` do body; só `admin` cria `admin`. Fecha o vetor de escalada de privilégio que a matriz RBAC abre ao permitir "criar morador / porteiro / gestor".
3. **Câmera sai de `visitantes` e entra em `portaria`.** O requisito antigo tinha "(pending)" no título; em vez de RENAMED + MODIFIED, usamos REMOVED em `visitantes` e ADDED em `portaria`, que é o dono natural da UX de validação.
4. **Nova capability `data-protection`** concentra `public_id`, máscara de CPF, QR sem PII, logs sem dados sensíveis e retenção. Alternativa descartada: espalhar esses requisitos por `moradores`/`visitantes` — duplicaria a regra de máscara e esconderia a política de IDs.
5. **Acessos recentes liberados para gestor/síndico** (só leitura, no próprio tenant), seguindo a linha "Portaria resumo / acessos" da matriz RBAC. O resumo diário continua exclusivo do porteiro.
6. **Status das páginas usa as rotas novas.** A tabela de "Implemented vs placeholder" já lista `/painel`, `/moradores` etc.; a renomeação no código é da change `pt-br-routes` (C9), protegida por redirect.

## Risks / Trade-offs

- [Specs à frente do código por várias changes] → `ACTION_PLAN.md` mapeia cada divergência para a change que a resolve; agentes devem tratar a spec como alvo, não como estado atual.
- [Mudança 403 → 404 cross-tenant pode confundir debug] → testes de C4 cobrem a matriz; logs internos (sem PII) continuam registrando a negação.
- [`gestor` criar outro `gestor`/`sindico` amplia poder no tenant] → restrito ao próprio tenant e auditável; diferenciação fina fica para a Fase 2 (D-03).
