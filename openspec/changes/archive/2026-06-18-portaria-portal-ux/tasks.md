# Tasks

## 1. Backend — QR token e validação

- [x] 1.1 Migration `003`: adicionar `token_acesso` (UUID, unique, index) em `acessos_qr`
- [x] 1.2 Atualizar model `AcessoQR` e schemas (`token_acesso`, `ValidarQRResponse` enriquecido)
- [x] 1.3 Corrigir `QRCodeService`: persistir token, QR encode token, lookup por token
- [x] 1.4 Enriquecer `POST /api/v1/visitantes/validar-qr` com nome visitante e unidade

## 2. Backend — API portaria

- [x] 2.1 Criar router `portaria.py` com `GET /portaria/resumo` e `GET /portaria/acessos-recentes`
- [x] 2.2 Registrar router em `main.py` com `require_porteiro` e filtro `condominio_id`
- [x] 2.3 Atualizar testes unitários de `QRCodeService`

## 3. Frontend — portal portaria

- [x] 3.1 Criar `PortariaSidebar` com nav (Início, Validar QR, Acessos)
- [x] 3.2 Refatorar `(portaria)/layout.tsx` para layout claro + sidebar
- [x] 3.3 Implementar `/portaria` (dashboard com resumo e atalhos)
- [x] 3.4 Mover validação QR para `/portaria/validar` com UX operacional
- [x] 3.5 Implementar `/portaria/acessos` (histórico recente)
- [x] 3.6 Criar `portaria.service.ts` e types; usar `formatApiError`

## 4. Verificação

- [x] 4.1 Gerar QR via Swagger, validar na UI `/portaria/validar` end-to-end
- [x] 4.2 Confirmar resumo e histórico refletem validações do porteiro
- [x] 4.3 Validar OpenSpec: `.\scripts\openspec.ps1 validate --all`
