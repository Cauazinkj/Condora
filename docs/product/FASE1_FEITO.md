# Fase 1 — o que foi feito

Plano C0–C13 concluído e enviado na branch `caua`.

## Onde abrir no browser

Suba o projeto na raiz do repositório:

```bash
docker compose up --build
```

| O quê | Endereço |
|-------|----------|
| **Aplicação** | http://localhost:3000 |
| API (Swagger) | http://localhost:8001/docs |

A porta do dia a dia é a **3000**. O login está em http://localhost:3000/login. Depois do login, cada papel cai na própria home:

| Papel | Home |
|-------|------|
| admin | `/admin/condominios` |
| gestor e síndico | `/painel` |
| porteiro | `/portaria` |
| morador | `/minha-unidade` |

Gestão também usa `/moradores`, `/visitantes`, `/veiculos` e `/acessos`. O porteiro valida o QR em `/portaria/validar`.

## O que cada change entregou

| # | O que ficou pronto |
|---|--------------------|
| C0 | Specs OpenSpec alinhadas às decisões do MVP (gestor, veículos, rotas pt-BR, QR, tenant). |
| C1 | Banco só pelo Alembic. O servidor não cria tabela ao subir. |
| C2 | Base de testes: API, PostgreSQL e Redis de teste, isolados do banco de desenvolvimento. |
| C3 | Papel `gestor`, com as mesmas permissões de `síndico` no MVP. |
| C4 | Recurso de outro condomínio responde 404, igual a id inexistente. QR de outro condomínio não revela dados. |
| C5 | QR de entrada geral: unidade opcional, uso único, janela de no máximo 24 h, CPF do visitante obrigatório. |
| C6 | A API identifica recurso por `public_id`. A chave interna não sai no JSON nem na rota. |
| C7 | Listagens e a validação do QR devolvem o CPF como `***.***.***-XX`. |
| C8 | Ação de admin em dado de condomínio grava `audit_logs`, sem CPF, senha ou token. |
| C9 | Rotas do painel em pt-BR. As URLs antigas em inglês redirecionam de forma permanente. |
| C10 | `/portaria/validar` lê o QR pela câmera. Se a câmera não abrir, o campo de colar o token continua. |
| C11 | CRUD de veículos com placa e TAG. Gestão cadastra no condomínio; morador só os próprios; porteiro só consulta. |
| C12 | `logs_acesso` com mais de 6 meses é apagado por `scripts/expurgar-logs.ps1`. `audit_logs` fica. |
| C13 | Smoke do fluxo visitante → QR → validação, filtro de CPF/senha/JWT nos logs, README e checklist do MVP fechados. |

## Fora deste plano

Fase 2 (fotos, push, app mobile, observabilidade) e Fase 3 (financeiro, reservas, hardware, facial, billing).
