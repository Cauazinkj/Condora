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

## API — checklist por endpoint

1. Autenticado?  
2. Papel permitido?  
3. Tenant (`condominio_id`) — exceto admin (+ audit)?  
4. Regra extra (ex.: morador só invalida/edita o que autorizou)?  
