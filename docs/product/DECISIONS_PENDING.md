# Decisões de review — Condora

> Review **congelado** em 2026-08-21 (D-01…D-31).  
> Legenda: `✅ decidido`

## Escopo / MVP

| ID | Resultado | Status |
|----|-----------|--------|
| D-01 | MVP oficial = **OpenSpec** (RBAC + tenant + portaria + auth) | ✅ |
| D-02 | Veículos na **Fase 1 (MVP)** — API + UI | ✅ |
| D-03 | Papéis: **`admin` (plataforma)** · **`gestor` (opera o condomínio)** · **`sindico` (papel jurídico)** · `porteiro` · `morador`. Ver abaixo. | ✅ |
| D-04 | Câmera QR na portaria **no MVP** | ✅ |

### D-03 — modelo de papéis (congelado)

| Nível | Papel | Função |
|-------|--------|--------|
| Plataforma Condora | `admin` | Cria condomínios, suporte, cross-tenant + audit |
| Operação do condomínio | `gestor` | **Quem usa o sistema no dia a dia**: moradores, porteiros, visitantes, veículos, logs |
| Representação jurídica | `sindico` | Papel do síndico legal. **No MVP: mesmas permissões que `gestor`** (pode ser a mesma pessoa). Fase 2 pode diferenciar (ex.: síndico só aprova/financeiro). |
| Portaria | `porteiro` | Validar QR, cadastrar visitante, ver acessos |
| Morador | `morador` | Autorizar visitante (QR de acesso ao condomínio) |

Quem cria morador/porteiro no tenant: **`gestor`**, **`sindico`** (MVP) e **`admin`**.

---

## Segurança / IDs

| ID | Resultado | Status |
|----|-----------|--------|
| D-10 | Sem PK interna na API · `public_id` / tokens · QR só com `token_acesso` | ✅ |
| D-11 | Cross-tenant → **404** · mesmo tenant papel errado → **403** | ✅ |
| D-12 | QR **uso único** | ✅ |
| D-13 | TTL **máx. 24h** (janela menor permitida) | ✅ |
| D-14 | CPF visitante **obrigatório** | ✅ |
| D-15 | Mascarar CPF em listagens **sim** | ✅ |
| D-16 | Bypass admin **mantém** + **audit log**; modo suporte formal = pós-MVP | ✅ |

---

## Domínio / UX

| ID | Resultado | Status |
|----|-----------|--------|
| D-20 | Rotas em **pt-BR** | ✅ |
| D-21 | QR = **acesso ao condomínio** (catraca/entrada geral). Unidade destino **opcional** (referência para portaria, não obrigatória para liberar). | ✅ |
| D-22 | Porteiro **pode** cadastrar visitante | ✅ |
| D-23 | Retenção de logs **6 meses** | ✅ |

### D-21 — modelo de acesso (congelado)

Inspiração: condomínios com **catraca/entrada central** (ex.: Peninsula), sem leitor por bloco/unidade.

```
Visitante apresenta QR
        ↓
   Validação no tenant
        ↓
  Liberação na ENTRADA GERAL
        ↓
  (opcional) porteiro vê “indo à unidade X” se informado
```

- O QR **não** amarra obrigatoriedade a `unidade_destino`
- Morador autoriza entrada no **condomínio**, não “só no próprio apto”
- Unidade/bloco pode ser campo opcional de observação (“visitar casa 14”)
- Autorizador (`morador_autorizador`) continua obrigatório para auditoria

---

## Infra

| ID | Resultado | Status |
|----|-----------|--------|
| D-30 | **Só Alembic** (também em local) | ✅ |
| D-31 | Ambiente **apenas local** nesta etapa | ✅ |

---

## Próximo passo

1. ~~Confirmar D-03 e D-21~~  
2. Congelar data do MVP em `SCOPE.md` ← **agora**  
3. Sincronizar OpenSpec com estas decisões (change dedicada)  
4. Implementar só depois do sync OpenSpec  

Sequência completa de execução: [ACTION_PLAN.md](./ACTION_PLAN.md).
