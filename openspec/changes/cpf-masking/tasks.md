# Tasks

> Cada grupo é um commit. Backend: `docker compose run --rm backend pytest -q`.

## 1. Artefatos da change — `docs(openspec): propõe change cpf-masking`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate cpf-masking --strict` sem erros

## 2. Utilitário — `feat(backend): mask_cpf`

- [x] 2.1 `mask_cpf` devolve `***.***.***-XX`. Teste unitário cobre os dois últimos dígitos e ignora pontuação

## 3. Moradores — `feat(moradores): listagem retorna CPF mascarado`

- [x] 3.1 `GET /moradores` mascara; `GET /moradores/{public_id}` e `/me` não. Teste dos dois

## 4. Visitantes — `feat(visitantes): listagem e validação de QR mascaram CPF`

- [x] 4.1 `GET /visitantes` e o visitante de `validar-qr` saem mascarados. Teste dos dois

## 5. Contrato — `test(backend): nenhuma listagem retorna CPF completo`

- [x] 5.1 As duas listagens e a validação não contêm os 11 dígitos do CPF gravado

## 6. Documentação — `docs(rbac): registra máscara de CPF nas listagens`

- [x] 6.1 Nota em `docs/domain/RBAC.md`

## Workflow follow-up

- Arquivar a change e marcar C7 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change cpf-masking`.
