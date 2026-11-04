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
| Listar visitantes | ✅ | ✅ | ✅ | ✅ | 🔒 próprios / que autorizou |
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

## Onde fica no código

- Papéis e grupos: `backend/app/core/roles.py` (`TIPOS_GESTAO` mantém gestor e síndico sempre juntos).
- Dependências em `backend/app/core/deps.py`:

| Dependência | Papéis | Uso |
|-------------|--------|-----|
| `require_admin` | admin | CRUD de condomínios, troca de papel |
| `require_gestao` | admin, gestor, sindico | listar/criar/desativar usuários, listar unidades |
| `require_residente` | morador, gestor, sindico | gerar QR |
| `require_porteiro` | porteiro | validar QR, `/portaria/resumo` |
| `require_leitura_acessos` | porteiro, gestor, sindico | `/portaria/acessos-recentes` |

- Frontend: `frontend/src/lib/auth-routes.ts` (home e rotas por papel; testes em `auth-routes.test.ts`).

**Pendências conhecidas:** rotas de gestão ainda em inglês (`/overview`, `/residents`…) até a C9; leitura e edição por id (`GET`/`PATCH /moradores/{id}`) ainda respondem 403 cross-tenant em vez de 404 até a C4; admin ainda não gera QR (`require_residente`) até a C5.

## API — checklist por endpoint

1. Autenticado?  
2. Papel permitido?  
3. Tenant (`condominio_id`) — exceto admin (+ audit)?  
4. Regra extra (ex.: morador só invalida/edita o que autorizou)?  
