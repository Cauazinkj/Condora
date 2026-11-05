# Regras de negócio — Condora

> **Status:** Congelado no review 2026-08-21  
> Formato: `BR-XXX` · Sincronizar OpenSpec em seguida

## Autenticação e sessão

| ID | Regra |
|----|--------|
| BR-001 | Login exige e-mail + senha de usuário com `ativo=true`. |
| BR-002 | Credenciais inválidas → erro genérico (não revelar se o e-mail existe). |
| BR-003 | Rate limit de login por IP. |
| BR-004 | Logout invalida tokens (blacklist Redis pelo `jti`). |
| BR-005 | Bootstrap do primeiro `admin` só com `SETUP_KEY`, se ainda não existir admin. |

## Papéis e autorização

| ID | Regra |
|----|--------|
| BR-010 | Todo usuário autenticado possui exatamente um `tipo`: `admin` \| `gestor` \| `sindico` \| `porteiro` \| `morador`. |
| BR-011 | `admin` opera cross-tenant (com audit). Demais papéis só no próprio `condominio_id`. |
| BR-012 | Autorização revalidada no backend; front só oculta rotas. |
| BR-013 | Porteiro não faz CRUD de moradores. |
| BR-014 | `gestor` é o operador do condomínio; `sindico` no MVP tem as **mesmas** capacidades que `gestor` (D-03). |
| BR-015 | Criar morador/porteiro/gestor no tenant: `gestor`, `sindico` e `admin`. |

## Hierarquia espacial

| ID | Regra |
|----|--------|
| BR-020 | Unidade → bloco → condomínio (quando unidade existir no cadastro). |
| BR-021 | Morador pode ter `unidade_id` (cadastro interno); isso **não** restringe o QR ao apto. |
| BR-022 | Porteiro e gestor exigem `condominio_id`; não exigem unidade. |
| BR-023 | `admin` de plataforma: sem `unidade_id` nem `condominio_id`. |

## Moradores / usuários

| ID | Regra |
|----|--------|
| BR-030 | CPF e e-mail únicos. |
| BR-031 | Senha só como bcrypt. |
| BR-032 | Soft delete (`ativo=false`). |
| BR-033 | Inativo não autentica. |

## Visitantes e QR — acesso ao condomínio (D-21)

| ID | Regra |
|----|--------|
| BR-040 | Visitante herda `condominio_id` de quem cadastra. |
| BR-041 | QR contém **somente** `token_acesso` (alta entropia). Sem CPF, nome ou IDs. |
| BR-042 | Janela `valido_de` … `valido_ate`. Fora → negado + log. |
| BR-043 | **Uso único** após validação ok (D-12). |
| BR-044 | Geram QR: `morador`, `gestor`, `sindico`, `admin`. Valida: `porteiro`. |
| BR-045 | Toda validação gera `LogAcesso` com `condominio_id` do porteiro. |
| BR-046 | QR libera acesso à **entrada geral do condomínio** (catraca/portaria central). Não exige unidade destino. |
| BR-047 | `unidade_destino` / observação de destino é **opcional** (ajuda o porteiro: “visitar casa 14”). |
| BR-048 | TTL máximo **24h**; janelas menores ok (D-13). |
| BR-049 | CPF do visitante **obrigatório** (D-14). |
| BR-050 | Porteiro pode cadastrar visitante (D-22). |
| BR-051 | Autorizador (`morador_autorizador` ou usuário que gerou) é obrigatório para auditoria. |

## Logs e auditoria

| ID | Regra |
|----|--------|
| BR-060 | Log: tipo, direção, status, refs opcionais, timestamp. |
| BR-061 | Listagem por tenant (exceto admin). |
| BR-062 | Logs append-oriented (não editáveis na app). |
| BR-063 | Retenção **6 meses** (D-23). |
| BR-064 | Admin acessando tenant → audit log (D-16). |

## Isolamento e anti-vazamento

| ID | Regra |
|----|--------|
| BR-070 | Lookup por `public_id` + check de tenant. |
| BR-071 | Outro tenant → **404**. Papel insuficiente no mesmo tenant → **403**. |
| BR-072 | Listagens não misturam condomínios (não-admin). |
| BR-073 | Portaria: nome visitante + autorizador + destino opcional; CPF mascarado em listas. |
| BR-074 | API sem PK interna (D-10). |

## Veículos (MVP — D-02)

| ID | Regra |
|----|--------|
| BR-080 | Placa e TAG RFID únicos quando preenchidos. |
| BR-081 | Veículo pertence a morador do mesmo tenant. |
