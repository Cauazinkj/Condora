# Fluxos de usuário — Condora

> **Status:** DRAFT · Fase 0

## F1 — Login

```
Usuário → /login → POST /auth/login
  ├─ sucesso → cookies HttpOnly + redirect por papel
  ├─ 401 → mensagem genérica
  └─ 429 → rate limit
```

## F2 — Morador autoriza visitante (entrada geral do condomínio)

```
1. Morador → /minha-unidade/visitantes
2. Cadastra visitante (nome + CPF obrigatório)
3. Gera QR (janela ≤ 24h) — libera ENTRADA GERAL do condomínio
4. Opcional: informar unidade/obs (“visitar casa 14”) só para o porteiro
5. Visitante apresenta QR na catraca/portaria central
6. Porteiro valida (câmera) → log permitido/negado
```

**Regras:** BR-040…051 · QR sem PII · unidade não obrigatória (D-21).

## F3 — Porteiro valida QR

```
1. Porteiro em /portaria/validar
2. Cola token / leitor USB (câmera = pós-MVP ou D-04)
3. POST /visitantes/validar-qr
4a. Válido → feedback com nome + unidade → Log permitido → limpa input
4b. Inválido → motivo → Log negado → limpa input
```

## F4 — Síndico opera moradores

```
/residents → listar (tenant) → criar (se permitido) → editar → soft delete (admin)
```

## F5 — Isolamento (fluxo de falha)

```
Síndico A tenta GET /moradores/{id_do_B}
  → backend nega (403 ou 404 — D-11)
  → sem dados do tenant B no body
```

## F6 — Logout

```
POST /auth/logout → limpa cookies → jti na blacklist Redis → /login
```

## Critérios de UX de segurança

- Não exibir stack traces
- Não exibir IDs internos em mensagens amigáveis
- CPF mascarado em listas
- Confirmação antes de desativar morador
