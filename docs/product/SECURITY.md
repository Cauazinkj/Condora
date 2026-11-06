# Segurança e Proteção de Dados — Condora

> **Status:** DRAFT · Fase 0  
> Princípio: **vazamento de dados condominiais é incidente grave**. Preferimos restrição a conveniência.

## 1. Ameaças relevantes (STRIDE resumido)

| Ameaça | Exemplo no Condora | Mitigação alvo |
|--------|--------------------|----------------|
| Spoofing | Login com credenciais vazadas | Rate limit, bcrypt, cookies seguros |
| Tampering | QR forjado / token adivinhável | Token criptograficamente forte, uso único/janela |
| Repudiation | “Eu não autorizei” | Log de acesso imutável (append-only na prática) |
| Information disclosure | Síndico A vê moradores do B | Tenant filter obrigatório + testes |
| Denial of service | Brute force login | Redis rate limit |
| Elevation of privilege | Porteiro acessa `/residents` | Middleware + checagem no backend (nunca só front) |

## 2. Política de identificadores (crítica)

### Problema

Expor IDs em URLs, JSON e QR facilita:

- Enumeração de recursos (`/moradores/{id}`)
- Correlação entre sistemas
- Ataques de IDOR se o backend falhar no check de tenant

### Estado atual do código

- PKs são **UUID v4** (melhor que inteiro sequencial)
- APIs ainda usam o **mesmo UUID interno** em rotas e respostas
- QR carrega `token_acesso` (UUID) — aceitável como segredo de curta duração **se** for uso controlado e não previsível

### Política alvo (proposta para review)

| Contexto | O que pode aparecer | O que NÃO deve |
|----------|---------------------|----------------|
| URL pública / marketing | Nada de IDs de domínio | UUID de morador/condomínio |
| API JSON (cliente autenticado) | Preferir **ID público opaco** (`public_id`) OU UUID **somente** com autorização forte | IDs internos de tabelas auxiliares sem necessidade |
| QR de acesso | **Apenas** `token_acesso` de alta entropia | CPF, nome, `unidade_id`, `morador_id` |
| Logs de aplicação | IDs internos OK | CPF, senha, token completo, refresh JWT |
| Respostas de erro | Mensagem genérica | “Morador 3fa85… não encontrado no condomínio X” |

**Regra de ouro:** o QR e qualquer link compartilhável **nunca** embutem PII nem hierarquia (bloco/unidade).

Ver ADR: [0001-uuid-and-external-identifiers.md](../adr/0001-uuid-and-external-identifiers.md).

## 3. Dados pessoais (LGPD) — classificação

| Dado | Classificação | Onde | Cuidados |
|------|---------------|------|----------|
| Nome | Pessoal | Morador, visitante | Exibir só a quem precisa (porteiro: nome do visitante OK) |
| CPF | Sensível no contexto BR | Morador (obrigatório), visitante (opcional) | Mascarar na UI (`***.***.***-XX`); nunca no QR; hash/cifrado em roadmap |
| E-mail / telefone | Pessoal | Morador | Não listar para porteiro sem necessidade |
| Foto | Pessoal | URLs | Storage privado + URL assinada (Fase 2) |
| Histórico de acesso | Pessoal / comportamental | `logs_acesso` | Retenção de 6 meses (D-23); acesso só síndico/porteiro do tenant |
| Senha | Segredo | `senha_hash` | Só bcrypt; nunca logar |

### Princípios LGPD (operacionais)

1. **Minimização** — API não devolve campo que a tela não usa  
2. **Limitação de finalidade** — visitante existe para acesso, não marketing  
3. **Retenção** — `logs_acesso` fica 6 meses e o que passa disso sai no `scripts/expurgar-logs.ps1`. `audit_logs` não entra nesse prazo.  
4. **Acesso** — RBAC + tenant; admin da plataforma ≠ síndico  
5. **Integridade** — soft delete; não apagar logs de auditoria sem processo  

## 4. Controles já previstos no projeto

- JWT em cookies **HttpOnly** (+ refresh rotativo)
- Blacklist de `jti` no Redis no logout
- Rate limit de login por IP
- `SETUP_KEY` para bootstrap do primeiro admin
- Filtro `condominio_id` no backend (admin bypass explícito)
- Soft delete de morador (`ativo=false`)

## 5. Controles a reforçar (pós-review)

| Item | Prioridade | Notas |
|------|------------|--------|
| Autorização IDOR em **todo** GET/PATCH por id | P0 | Nunca confiar só no front |
| Respostas sem vazamento de existência cross-tenant | P0 | Preferir 404 genérico vs 403 revelador (decidir no review) |
| Mascaramento de CPF nas listagens | P0 | |
| Token QR com expiração curta + uso único (ou N usos explícitos) | P0 | |
| Headers de segurança no Next/API | P1 | CSP, HSTS (prod), etc. |
| `public_id` separado do PK interno | P1 | Ver ADR 0001 |
| Criptografia de CPF em repouso | P2 | |
| Audit log de ações administrativas | P2 | |
| Pentest / checklist OWASP API Top 10 | P1 antes de produção real | |

## 6. Regras para agentes e desenvolvedores

1. **Backend é a autoridade** de autorização — middleware Next é UX, não segurança.
2. Qualquer novo endpoint com `{id}` **deve** ter cenário OpenSpec de cross-tenant negado.
3. Não logar body com CPF, senha ou tokens.
4. Não colocar segredos no repositório (`.env` só via `.env.example` sem valores reais).
5. Mudanças de modelo de ID / PII **exigem ADR**.

## 7. Resposta a incidente (mínimo)

1. Revogar sessões (blacklist ampla / rotacionar `SECRET_KEY` se comprometida)
2. Invalidar QRs ativos do tenant afetado
3. Avaliar escopo do vazamento (quais tabelas / logs)
4. Registrar postmortem em `docs/adr/` ou `docs/product/incidents/` (criar quando necessário)

## 8. Relação com o review

Este documento lista a **direção**. O congelamento acontece em [DECISIONS_PENDING.md](./DECISIONS_PENDING.md) item a item.
