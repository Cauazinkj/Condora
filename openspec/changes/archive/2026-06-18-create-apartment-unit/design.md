## Context

Hierarquia tenant: `Condominio` → `Bloco` → `Unidade` → `Morador`. Models e migration 002 já existem; falta a camada API e UI.

## Goals / Non-Goals

**Goals:**
- Admin consegue cadastrar condomínio com bloco e apartamento inicial
- Admin consegue adicionar unidades a blocos existentes
- Formulário de moradores lista unidades cadastradas

**Non-Goals:**
- CRUD completo (editar/excluir condomínio)
- Gestão de blocos/unidades pelo síndico
- Validação avançada de CNPJ

## Decisions

### REST aninhado sob `/condominios`

- `POST/GET /condominios` — admin
- `POST /condominios/onboard` — condomínio + bloco + unidade em uma transação
- `POST/GET /condominios/{id}/blocos` — admin
- `POST /blocos/{id}/unidades` — admin
- `GET /unidades` — admin e sindico (filtro opcional `condominio_id`)

Alternativa descartada: um único endpoint flat `/unidades` sem contexto — perde clareza da hierarquia.

### Unidade única por bloco

Validar em aplicação que `(bloco_id, numero)` não duplica.

## Risks / Trade-offs

- **[Bootstrap manual]** Admin precisa cadastrar condomínio antes de moradores → mitigado com endpoint `onboard` e UI única
