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
2. Câmera lê o QR. Se a câmera for recusada ou não existir, cola o token ou usa leitor USB
3. POST /visitantes/validar-qr
4a. Válido → "Acesso permitido", com nome e unidade quando houver → log permitido → limpa
4b. Já utilizado → "QR já utilizado" e o motivo
4c. Expirado → "QR expirado" e o motivo
4d. Outra negativa → "Acesso negado" e o motivo → log negado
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
