# Tasks

## 1. Backend — schemas e endpoints

- [x] 1.1 Adicionar schemas `BlocoCreate/Response`, `UnidadeCreate/Response`, `UnidadeListItem`, `CondominioOnboardRequest/Response` em `schemas.py`
- [x] 1.2 Criar router `condominios.py` com onboard, listagem, blocos e unidades
- [x] 1.3 Registrar router em `main.py`

## 2. Frontend — admin e moradores

- [x] 2.1 Criar types e `condominios.service.ts`
- [x] 2.2 Implementar UI em `/admin/condominios` (onboard + listagem + adicionar unidade)
- [x] 2.3 Substituir campo UUID por select de unidades em `residents/page.tsx`

## 3. Verificação

- [x] 3.1 Validar OpenSpec: `.\scripts\openspec.ps1 validate --all`
