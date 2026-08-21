# Escopo do Produto — Condora

> **Status:** MVP **congelado** · Review 2026-08-21  
> **Última atualização:** 2026-08-21  
> **MVP oficial:** OpenSpec + decisões em [DECISIONS_PENDING.md](./DECISIONS_PENDING.md)

## 1. Visão

**Condora** é uma plataforma web de gestão condominial com controle de acesso digital. A visão de longo prazo é um **SaaS multi-condomínio** (multi-tenant) com módulos de portaria, moradores, visitantes, e depois financeiro, reservas e integração com hardware.

Nome de produto: **Condora** (legado no README: “Condomínio Digital”).

## 2. Problema

Condomínios ainda controlam visitantes com listas em papel, ligações para o morador e liberação manual na portaria. Isso gera:

- Filas e erros de identificação
- Falta de rastreio (quem entrou, quando, autorizado por quem)
- Risco de liberar pessoa errada ou sem autorização
- Dados sensíveis (CPF, telefone, histórico) espalhados sem controle

## 3. Proposta de valor (MVP candidato)

Permitir que:

1. **Morador/síndico** cadastre visitante e gere um **QR de acesso temporário**
2. **Porteiro** valide o QR na entrada e registre o resultado
3. O sistema mantenha **log de acessos** por condomínio
4. Tudo isso com **isolamento entre condomínios** e autenticação por papel

## 4. Personas

| Persona | Papel no sistema | Necessidade principal |
|---------|------------------|------------------------|
| Administrador da plataforma | `admin` | Criar condomínios, bootstrap, suporte cross-tenant |
| Gestor do condomínio | `gestor` | Operar o sistema: moradores, porteiros, visitantes, veículos |
| Síndico (jurídico) | `sindico` | Representação legal; no MVP mesmas permissões que gestor |
| Porteiro | `porteiro` | Validar QR na entrada geral, cadastrar visitante, ver acessos |
| Morador | `morador` | Autorizar visitante (QR de acesso ao condomínio) |

## 5. Escopo candidato do MVP (a confirmar no review)

### 5.1 Dentro (IN)

| Capacidade | Notas |
|------------|--------|
| Auth (login, refresh, logout, me) | Cookies HttpOnly + JWT + Redis |
| RBAC por papel | `admin` · `gestor` · `sindico` · `porteiro` · `morador` (D-03) |
| Hierarquia Condomínio → Bloco → Unidade | Cadastro espacial; unidade **não** obriga o QR |
| CRUD de usuários do tenant | Gestor/síndico no tenant; admin plataforma |
| Visitantes + QR | Acesso à **entrada geral** do condomínio; unidade opcional; uso único; TTL ≤ 24h; CPF obrigatório |
| Câmera QR na portaria | No MVP (D-04) |
| Veículos + TAG (API + UI) | Incluído no MVP (D-02) |
| Logs de acesso | Retenção 6 meses (D-23) |
| Isolamento por `condominio_id` | Admin bypass + audit (D-16) |
| Front por papel | Rotas pt-BR (D-20) |
| Segurança | Sem PK na API; `public_id`/tokens; CPF mascarado; cross-tenant 404 |

### 5.2 Fora (OUT) — pós-MVP

- Módulo financeiro / boletos
- Reserva de áreas comuns
- App mobile nativo
- Hardware (Intelbras, Hikvision), facial em produção
- Multi-condomínio “painel SaaS” self-service completo
- Notificações push
- Upload de fotos em produção (pode ficar stub)
- Modo suporte formal (impersonate tenant) — evolução de D-16

## 6. Dois escopos históricos (para decidir)

| Fonte | O que diz |
|-------|-----------|
| README inicial | Moradores + visitantes + QR + validação + log |
| OpenSpec atual | Acima **+** RBAC completo, tenant, Redis, shells por papel, portaria UX, admin condomínios |

**Recomendação aplicada (D-01 ✅):** MVP oficial = OpenSpec + decisões de review congeladas. README e código alinhados depois do sync OpenSpec.

## 7. Critérios de sucesso do MVP (proposta)

- [ ] Porteiro valida QR em &lt; 5 s (fluxo feliz)
- [ ] Zero leitura cross-tenant em testes de isolamento
- [ ] Sessão invalidável (logout + blacklist Redis)
- [ ] CPF/PII não vazam em logs de aplicação nem em respostas desnecessárias
- [ ] Identificadores externos seguem política de [SECURITY.md](./SECURITY.md) (após ADR)
- [ ] Documentação Fase 0 revisada e MVP congelado

## 8. Stack (decisão atual)

| Camada | Tecnologia |
|--------|------------|
| Backend | Python 3.12, FastAPI, SQLAlchemy async, Alembic |
| DB | PostgreSQL 16 |
| Cache/sessão | Redis 7 |
| Frontend | Next.js, TypeScript, Tailwind, TanStack Query |
| Infra local | Docker Compose |

## 9. Fora de escopo de produto (sempre)

- Consultoria jurídica / emissão de documentos legais
- Substituição completa de sistemas contábeis do condomínio (fase 3+ no máximo)
- Garantia de hardware de terceiros sem contrato de integração

## 10. Próximo review

Itens abertos em [DECISIONS_PENDING.md](./DECISIONS_PENDING.md).
