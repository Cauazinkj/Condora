# Design

## Context

Ver proposal.md — Why. Pontos do código que moldam a abordagem:

- `moradores.tipo` é `String(20)` livre; os papéis aparecem como tuplas literais espalhadas (`("morador", "sindico")`, `("admin", "porteiro")`…) em `moradores.py`, `admin.py` e `condominios.py`.
- `TIPOS_VALIDOS` existe em `deps.py`, mas ninguém o usa; só `TipoUpdateRequest` valida `tipo`, com outra lista literal.
- `require_sindico = require_roles("sindico", "admin")` protege as rotas de gestão; `require_residente` protege a geração de QR.
- `POST` e `DELETE /moradores` usam `require_admin`.
- `/portaria/*` usa `require_porteiro` e filtra por `condominio_id` do usuário logado.

## Goals / Non-Goals

**Goals:**
- Gestor operando o próprio condomínio com o mesmo resultado de autorização do síndico em todo endpoint.
- Papéis definidos num lugar só, para que um papel novo não exija caçar tuplas pelo código.

**Non-Goals:**
- 404 cross-tenant nas rotas de leitura/edição por id já existentes (C4).
- `public_id` (C6), regras de TTL e unidade opcional do QR (C5), rotas pt-BR (C9).
- Tela de admin para gerenciar papéis.

## Decisions

1. **Papéis em `app/core/roles.py`**, sem dependência de FastAPI ou banco: `TIPOS_VALIDOS`, `TIPOS_GESTAO = ("gestor", "sindico")`, `TIPOS_COM_UNIDADE = ("morador", "sindico")`, `TIPOS_SO_COM_CONDOMINIO = ("porteiro", "gestor")`. Schemas e deps importam daí. Alternativa descartada: manter em `deps.py` — `schemas.py` passaria a importar FastAPI, banco e Redis só para validar um campo.
2. **Validação de `tipo` em `MoradorCreate`, não em `MoradorBase`.** `MoradorResponse` herda de `MoradorBase`; validar ali faria a resposta falhar para qualquer registro antigo com tipo fora da lista.
3. **`require_sindico` → `require_gestao` em commit de refactor próprio**, sem mudar comportamento; o commit seguinte inclui `gestor`. Gestor e síndico sempre entram juntos via `TIPOS_GESTAO`, o que garante o cenário "Gestor and sindico share permissions".
4. **Tenant na criação por gestor/síndico:** o `condominio_id` do corpo é substituído pelo do usuário logado; unidade de outro condomínio responde **404 "Unidade não encontrada"**, sem revelar que existe (D-11). Gestor/síndico sem `condominio_id` (dado legado) recebe 403.
5. **`tipo=admin` por não-admin → 403**, checado antes das demais validações: é papel sem permissão dentro do próprio tenant (D-11), não recurso de outro tenant.
6. **Desativação por gestor/síndico:** alvo de outro condomínio → 404. Admin não tem `condominio_id`, então também é 404 para gestor/síndico.
7. **Troca de papel (`PATCH /admin/moradores/{id}/tipo`) para gestor ou porteiro** limpa `unidade_id` e exige que o usuário já tenha `condominio_id` (400 caso contrário). O porteiro passa a ter a mesma exigência: porteiro sem condomínio quebra `/portaria/*`.
8. **Acessos recentes:** nova dependência `require_leitura_acessos = require_roles("porteiro", *TIPOS_GESTAO)`. A query já filtra pelo `condominio_id` do usuário. Admin fica de fora (matriz RBAC: ❌).
9. **QR por gestor:** gestor entra em `require_residente`. Sem unidade, cai no ramo já existente que exige `unidade_destino_id` do próprio condomínio (o mesmo do síndico sem unidade).
10. **Vitest no frontend, ambiente `node`, sem jsdom:** só lógica pura por enquanto (`auth-routes`). Script `npm test` → `vitest run`. Home do gestor = `/overview` até a C9 renomear para `/painel`.

## Risks / Trade-offs

- [Nome `require_residente` passa a incluir gestor, que não reside] → renomear fica para a C5, que reescreve as regras do QR.
- [Porteiro sem condomínio agora é recusado na troca de papel] → só afeta trocar admin para porteiro, combinação que já gerava um porteiro inutilizável.
- [Testes de frontend só cobrem lógica pura] → páginas continuam verificadas por `type-check`; testes de componente entram quando houver jsdom (fora do MVP).
