# Matriz RBAC — Condora

> **Status:** Congelado no review 2026-08-21 (D-03)  
> Legenda: ✅ permitido · ❌ negado · 🔒 condicionado

## Papéis

| Papel | Escopo | Home |
|-------|--------|------|
| `admin` | Plataforma (todos os tenants) | `/admin/condominios` |
| `gestor` | Opera o condomínio (`condominio_id`) | `/painel` |
| `sindico` | Jurídico; **MVP = mesmas permissões que `gestor`** | `/painel` |
| `porteiro` | Portaria do tenant | `/portaria` |
| `morador` | Autoriza visitantes do condomínio | `/minha-unidade` |

`gestor` e `sindico` compartilham shell de gestão no MVP. Fase 2 pode restringir `sindico`.

## Matriz de capacidades

| Capacidade | admin | gestor | sindico | porteiro | morador |
|------------|:-----:|:------:|:-------:|:--------:|:-------:|
| Login / logout / me | ✅ | ✅ | ✅ | ✅ | ✅ |
| Setup primeiro admin | 🔒* | ❌ | ❌ | ❌ | ❌ |
| CRUD condomínios | ✅ | ❌ | ❌ | ❌ | ❌ |
| Painel / métricas | ✅ | ✅ | ✅ | ❌ | ❌ |
| Listar moradores | ✅ | ✅ | ✅ | ❌ | ❌ |
| Criar morador / porteiro / gestor | ✅ | ✅ | ✅ | ❌ | ❌ |
| Soft delete no tenant | ✅ | ✅ | ✅ | ❌ | ❌ |
| Cadastrar visitante | ✅ | ✅ | ✅ | ✅ | ✅ |
| Listar visitantes | ✅ | ✅ | ✅ | ✅ | 🔒 só quem cadastrou ou autorizou |
| Gerar QR (acesso ao **condomínio**) | ✅ | ✅ | ✅ | ❌ | ✅ |
| Validar QR (câmera) | ❌ | ❌ | ❌ | ✅ | ❌ |
| Portaria resumo / acessos | ❌ | ✅ `/acessos` | ✅ | ✅ | ❌ |
| Veículos | ✅ | ✅ | ✅ | 🔒 consulta | 🔒 próprios |

\* Setup: só se não existir admin + `SETUP_KEY`.

## Rotas frontend

| Prefixo | Papéis |
|---------|--------|
| `/admin/*` | admin |
| `/painel`, `/moradores`, `/visitantes`, `/veiculos`, `/acessos` | admin, gestor, sindico |
| `/portaria/*` | porteiro |
| `/minha-unidade/*` | morador |
| `/login`, `/` | público |

**Regra:** middleware Next = UX; API = segurança.

## Cadastro de usuários no tenant

| Regra | Resposta |
|-------|----------|
| `tipo` fora dos cinco papéis | 422 |
| `morador` / `sindico` sem `unidade_id` | 400 |
| `gestor` / `porteiro` sem `condominio_id` (admin cadastrando) | 400 |
| Gestor ou síndico cadastrando `admin` | 403 |
| Gestor ou síndico cadastrando: `condominio_id` do corpo | ignorado — vale o de quem cadastra |
| Unidade ou usuário de outro condomínio (gestor/síndico) | 404 |
| Gestor ou síndico sem `condominio_id` (dado legado) | 403 |

## Isolamento entre condomínios

Quem não é admin e não tem `condominio_id` não casa com registro de `condominio_id` nulo. A comparação está em `pertence_ao_tenant` / `get_in_tenant_or_404` (`backend/app/core/deps.py`).

| Situação | Resposta |
|----------|----------|
| `GET` ou `PATCH /moradores/{id}` de outro condomínio, ou id inexistente | 404, mesmo corpo |
| O próprio id, mesmo sem `condominio_id` | 200 |
| Porteiro lendo outro usuário do próprio condomínio | 403 |
| Visitante ou unidade de outro condomínio na geração do QR | 404, mesmo corpo de "não encontrado" |
| Token de QR emitido em outro condomínio | `valido: false`, igual a token desconhecido; o QR não é consumido e o log não grava o `visitante_id` |
| Listagem ou `/portaria/resumo` sem `condominio_id` | 403 "Usuário sem condomínio vinculado" |
| Rota exclusiva de admin (`/condominios/{id}/blocos`, troca de papel) | 403, igual para id existente e inexistente |

## Onde fica no código

- Papéis e grupos: `backend/app/core/roles.py` (`TIPOS_GESTAO` mantém gestor e síndico sempre juntos).
- Dependências em `backend/app/core/deps.py`:

| Dependência | Papéis | Uso |
|-------------|--------|-----|
| `require_admin` | admin | CRUD de condomínios, troca de papel |
| `require_gestao` | admin, gestor, sindico | listar/criar/desativar usuários, listar unidades |
| `require_autoriza_visita` | morador, gestor, sindico, admin | gerar QR |
| `require_porteiro` | porteiro | validar QR, `/portaria/resumo` |
| `require_leitura_acessos` | porteiro, gestor, sindico | `/portaria/acessos-recentes` |

- Frontend: `frontend/src/lib/auth-routes.ts` (home e rotas por papel; testes em `auth-routes.test.ts`). Rotas de gestão em pt-BR (`/painel`, `/moradores`, `/visitantes`, `/veiculos`, `/acessos`); `/overview`, `/residents`, `/visitors`, `/vehicles` e `/access-control` redirecionam de forma permanente. A API identifica recurso por `public_id`; a PK interna não sai no JSON nem na rota. Listagens de moradores e visitantes, e a validação do QR, devolvem o CPF como `***.***.***-XX`. Ação de admin sobre dado de condomínio grava `audit_logs` (ator, ação, condomínio, `public_id` do recurso), sem CPF, senha ou token.

## API — checklist por endpoint

1. Autenticado?
2. O papel tem essa operação em algum condomínio? Se não (`require_admin`, `require_porteiro`, `require_gestao`), 403 antes da consulta.
3. O recurso é do tenant (`condominio_id`), exceto admin? Ausente ou outro condomínio → 404. Validar QR é a exceção: `valido: false`, sem dados do outro condomínio.
4. A operação é permitida para esse papel no próprio condomínio? Se não, 403.
5. Regra extra (ex.: morador só edita o próprio perfil)?  
