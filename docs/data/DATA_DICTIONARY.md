# Dicionário de dados — Condora

> **Status:** DRAFT · Fase 0  
> PII = dado pessoal. Sensível = tratar com mascaramento / minimização.

## condominios

| Coluna | Tipo | Nulo | PII | Notas |
|--------|------|------|-----|-------|
| id | uuid | não | — | PK interna |
| nome | varchar(200) | não | — | |
| cnpj | varchar(18) | não | empresarial | Único |
| endereco, cidade, estado, cep | varchar | não | endereço | |
| ativo | bool | não | — | |
| created_at / updated_at | timestamptz | — | — | |

## blocos / unidades

Hierarquia espacial. Sem PII direta. `unidades.numero` é identificador humano dentro do bloco.

## moradores

| Coluna | PII | Exposição API |
|--------|-----|---------------|
| id | — | Hoje sim; proposta: `public_id` |
| cpf | **sim** | Mascarar em listagens |
| email | **sim** | Só papéis que precisam |
| telefone | **sim** | Idem |
| senha_hash | segredo | **Nunca** |
| tipo | `admin` \| `gestor` \| `sindico` \| `porteiro` \| `morador` | Sim |
| condominio_id / unidade_id | — | Unidade = cadastro; não obriga QR (D-21) |
| ativo | — | Sim |

## visitantes

| Coluna | PII | Notas |
|--------|-----|-------|
| nome | sim | Necessário na portaria |
| cpf | sim (opcional) | Não colocar no QR |
| telefone | sim | Minimizar |
| condominio_id | — | Tenant |

## acessos_qr

| Coluna | Segurança / negócio |
|--------|---------------------|
| id | Interno; **não** vai no QR |
| token_acesso | Segredo; **acesso à entrada geral do condomínio** (D-21) |
| unidade_destino_id | **Opcional** — referência para porteiro |
| observacao | Ex.: “visitar casa 14” |
| codigo_qr | Legado — candidata a remoção |
| usado / valido_* | Uso único + janela ≤ 24h |

## logs_acesso

Append-oriented. Contém FKs opcionais + status. Retenção: D-23.

## veiculos

No MVP (D-02). Pertence ao morador do condomínio; a API não copia `condominio_id`. Placa é dado identificável e única. TAG RFID é única quando preenchida; vazia fica nula. Soft delete em `ativo`. Página `/veiculos`.
