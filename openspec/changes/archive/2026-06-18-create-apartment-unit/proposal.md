## Why

O banco tem models de `Condominio`, `Bloco` e `Unidade`, mas não há endpoints nem UI para cadastrá-los. Sem unidades, o formulário de moradores exige um UUID manual — impossível de usar no MVP.

## What Changes

- Endpoints admin para criar e listar condomínios, blocos e unidades (apartamentos)
- Endpoint de onboarding que cria condomínio + bloco + primeira unidade em uma transação
- Schemas Pydantic para `Bloco` e `Unidade`
- Página admin `/admin/condominios` com formulário de cadastro e listagem
- Dropdown de unidades no cadastro de moradores (substituir campo UUID manual)

## Capabilities

### New Capabilities

- `condominios`: CRUD mínimo de condomínios, blocos e unidades para bootstrap do tenant

### Modified Capabilities

- `frontend`: admin condominios deixa de ser placeholder; moradores usa seletor de unidade

## Impact

- **Backend:** `schemas.py`, novo `condominios.py`, `main.py`
- **Frontend:** `admin/condominios/page.tsx`, service/types, `residents/page.tsx`
- **Papéis:** admin (criação); sindico/admin (listagem de unidades para moradores)
- **Migrations:** nenhuma (tabelas já existem)
