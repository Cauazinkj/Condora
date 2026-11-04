# Proposal

## Why

O review de 2026-08-21 congelou as decisões do MVP (D-01…D-31 em `docs/product/DECISIONS_PENDING.md`), mas as specs OpenSpec ainda descrevem o comportamento anterior: sem papel `gestor`, veículos fora do MVP, QR preso à unidade, cross-tenant com 403 e rotas em inglês. Como D-01 define que o MVP oficial **é** o OpenSpec, as specs precisam refletir as decisões antes de qualquer implementação (passo 3 de `DECISIONS_PENDING.md`, change C0 de `docs/product/ACTION_PLAN.md`).

Esta change altera **apenas specs** (contrato de comportamento). O código é ajustado nas changes C1–C13.

## What Changes

- **Escopo do MVP** passa a incluir veículos + TAG (API e UI), papel `gestor` e câmera QR na portaria (D-01, D-02, D-03, D-04).
- **Papéis**: conjunto oficial `admin` · `gestor` · `sindico` · `porteiro` · `morador`; `sindico` com as mesmas permissões de `gestor` no MVP (D-03).
- **Gestão de moradores**: listar, criar e desativar no tenant passa a ser permitido a `gestor` e `sindico`, além de `admin`. **BREAKING** (hoje criar e desativar são só `admin`).
- **Cross-tenant**: recurso de outro condomínio responde **404**; papel errado no mesmo tenant responde **403** (D-11). **BREAKING** (hoje cross-tenant responde 403).
- **Bypass de admin** mantido, com **registro em audit log** (D-16).
- **Visitantes**: CPF obrigatório (D-14); porteiro pode cadastrar (D-22).
- **QR**: libera a **entrada geral** do condomínio; unidade de destino **opcional** (D-21); **uso único** (D-12); validade **máxima de 24h** (D-13); quem gera fica registrado como autorizador. **BREAKING** (hoje a unidade é obrigatória e morador sem unidade recebe 400).
- **Câmera QR** na portaria deixa de ser "pendente" e vira requisito do MVP, com fallback de colar token (D-04).
- **Proteção de dados**: API não expõe PK interna (`public_id`/tokens) (D-10); CPF mascarado em listagens (D-15); QR sem PII; logs de acesso retidos por 6 meses (D-23).
- **Rotas do front em pt-BR**: `/painel`, `/moradores`, `/visitantes`, `/veiculos`, `/acessos`, com redirect das rotas antigas (D-20). **BREAKING** para bookmarks (mitigado por redirect).

## Capabilities

### New Capabilities

- `data-protection`: identificadores externos (sem PK interna na API), mascaramento de CPF, ausência de PII no QR e retenção de logs de acesso.

### Modified Capabilities

- `project`: limites do escopo do MVP passam a incluir veículos, `gestor` e câmera QR.
- `auth`: conjunto oficial de papéis e proteção de rotas do front com paths pt-BR.
- `tenancy`: cross-tenant 404 / papel errado 403; audit log do bypass de admin; resolução de `condominio_id` para `gestor`.
- `moradores`: listar/criar/desativar por `gestor` e `sindico`; página `/moradores`.
- `visitantes`: CPF obrigatório; porteiro cadastra; QR de entrada geral com unidade opcional, uso único e TTL ≤ 24h; páginas `/visitantes`; requisito de câmera migra para `portaria`.
- `portaria`: validação por câmera com fallback manual; feedback com unidade apenas quando informada; cadastro de visitante pela portaria.
- `frontend`: homes por papel e rotas de gestão em pt-BR; redirect das rotas legadas.

## Impact

- **Papéis afetados:** todos (`admin`, `gestor`, `sindico`, `porteiro`, `morador`).
- **Tenant isolation:** muda o status de resposta cross-tenant (403 → 404) e adiciona audit do bypass de admin; nenhum dado novo fora de `condominio_id`.
- **Redis / migrations:** nenhuma nesta change (só specs). Changes seguintes vão precisar de migrations para `gestor`, `public_id`, CPF obrigatório do visitante, unidade opcional no QR e tabela de audit.
- **Código:** nenhum arquivo de código alterado. Specs passam a divergir do código de propósito até as changes C1–C13 serem aplicadas; `docs/product/ACTION_PLAN.md` mapeia cada divergência para a change que a resolve.
