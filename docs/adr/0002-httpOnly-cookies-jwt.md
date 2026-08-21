# ADR 0002 — Sessão via cookies HttpOnly + JWT

- **Status:** Aceito (implementado)
- **Data:** 2026-08-21

## Contexto

O frontend Next.js e a API FastAPI precisam de sessão autenticada com papéis e `condominio_id`.

## Decisão

- Emitir JWT (access + refresh) em cookies **HttpOnly**
- Claims: `sub`, `tipo`, `type`, `jti`, `exp`, `condominio_id` (quando houver)
- Logout e invalidação via blacklist Redis do `jti`
- Rate limit de login por IP no Redis
- Cookie `user_tipo` para middleware de rotas (UX; **não** autoridade de segurança)

## Consequências

- Reduz XSS roubando token via `localStorage`
- CSRF precisa de atenção em produção (SameSite, origem)
- Backend permanece a fonte da verdade de autorização

## Alternativas

- Bearer no `Authorization` header (mobile futuro pode coexistir)
- Sessões server-side opacas só no Redis (mais simples de revogar; mais estado)
