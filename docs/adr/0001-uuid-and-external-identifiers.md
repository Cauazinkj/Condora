# ADR 0001 — Identificadores internos vs externos

- **Status:** Aceito (D-10 ✅)
- **Data:** 2026-08-21
- **Decisões relacionadas:** D-10, SECURITY.md §2

## Contexto

O Condora lida com dados sensíveis de pessoas e condomínios. Expor a chave primária (`id`) em URLs, responses e mensagens facilita:

1. Enumeração e correlação de recursos
2. Exploração de IDOR se um filtro de tenant falhar
3. Vazamento acidental em prints, tickets e analytics

Hoje todas as PKs são **UUID v4** (já superiores a inteiros sequenciais). Ainda assim, o mesmo UUID interno aparece na API.

O QR de acesso já usa `token_acesso` separado do `acessos_qr.id` — padrão correto a generalizar.

## Decisão (proposta)

1. **Manter UUID como PK interna** no PostgreSQL.
2. **Não colocar PK de entidades PII no QR** — apenas `token_acesso` (já é a regra).
3. **Introduzir `public_id` (UUID v4 ou ULID)** nas entidades expostas na API (`moradores`, `visitantes`, `condominios`) e usar **somente** `public_id` em rotas/JSON públicos da API.
4. Joins e FKs continuam no `id` interno.
5. Até a migração, documentar risco residual: UUID interno na API + obrigatoriedade de testes IDOR.

## Consequências

**Positivas**

- Rotação/revogação futura de identificador externo sem reescrever FKs
- Menor vazamento de estrutura interna
- Alinha QR e API no princípio “segredo/opaco ≠ PK”

**Negativas**

- Migration + dual lookup no início
- Mais disciplina nos schemas Pydantic

## Alternativas consideradas

| Alternativa | Por que não (ainda) |
|-------------|---------------------|
| Só UUID interno para sempre | Aceitável a curto prazo se IDOR estiver blindado; fraco como política de longo prazo |
| IDs inteiros sequenciais | Rejeitado — enumeração trivial |
| Hashids / nanoid só no front | Segurança falsa se o backend aceitar o interno |

## Critério de aceite desta ADR

- [x] Review marca D-10 (aceito em 2026-08-21)
- [x] Se aceita: change OpenSpec + migration — `public-id-external-identifiers`, migration `006`
- [ ] Se rejeita: manter UUID na API **e** checklist obrigatório de testes cross-tenant em todo endpoint com `{id}`
