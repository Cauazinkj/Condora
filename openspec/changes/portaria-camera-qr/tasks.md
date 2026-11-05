# Tasks

> Cada grupo é um commit. Frontend: `docker compose run --rm --no-deps frontend npx vitest run` e `npm run type-check`.

## 1. Artefatos da change — `docs(openspec): propõe change portaria-camera-qr`

- [x] 1.1 Validar a change: `.\scripts\openspec.ps1 validate portaria-camera-qr --strict` sem erros

## 2. Biblioteca — `build(frontend): adiciona html5-qrcode`

- [x] 2.1 Dependência no `package.json`. O type-check segue passando sem importá-la ainda

## 3. Scanner — `feat(portaria): componente QrScanner com permissão de câmera`

- [x] 3.1 Componente lê a câmera e avisa se ela for recusada. Teste cobre `tokenDoQr` (só UUID) e a mensagem de câmera indisponível

## 4. Página — `feat(portaria): /portaria/validar usa scanner com fallback manual`

- [x] 4.1 A página envia o token lido pelo mesmo `validarQR`. O campo manual permanece. Type-check passa

## 5. Feedback — `feat(portaria): feedback de válido, usado e expirado`

- [x] 5.1 Título próprio para permitido, já utilizado e expirado; as outras negativas mostram o `motivo`. Teste da classificação

## 6. Documentação — `docs(ux): portaria valida QR pela câmera`

- [ ] 6.1 `docs/ux/USER_FLOWS.md` descreve câmera e fallback. O README deixa de listar câmera QR como fase 2

## Workflow follow-up

- Arquivar a change e marcar C10 como ✅ em `docs/product/ACTION_PLAN.md`: `docs(openspec): arquiva change portaria-camera-qr`.
