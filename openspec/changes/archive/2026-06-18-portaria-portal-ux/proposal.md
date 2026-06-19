## Why

O porteiro hoje cai numa tela única e crua — campo de texto escuro para colar QR — sem navegação, contexto do condomínio ou visão do fluxo de visitantes. Isso prejudica o uso diário na portaria e não escala quando novas funções (encomendas, ocorrências, veículos) forem adicionadas. Além disso, o fluxo de QR tem um bug: o token escaneado não corresponde ao que está persistido no banco.

## What Changes

- Portal de portaria com **layout navegável** (sidebar + header), alinhado visualmente ao restante do Condora
- **Página inicial** `/portaria` com resumo do turno (acessos recentes, atalhos)
- **Validação de QR** em rota dedicada `/portaria/validar` com UX operacional (feedback claro, dados do visitante/unidade)
- **Histórico de acessos** `/portaria/acessos` com últimas entradas do condomínio do porteiro
- **Correção do fluxo QR**: persistir token de acesso (UUID) para lookup; imagem QR gerada sob demanda na autorização
- **Resposta enriquecida** em `POST /api/v1/visitantes/validar-qr` (nome do visitante, unidade, horário)
- **Endpoints de portaria** para resumo e logs recentes (porteiro, filtrado por `condominio_id`)
- Preparar estrutura de rotas para futuras features (placeholders desabilitados ou "em breve")

## Capabilities

### New Capabilities

- `portaria`: portal do porteiro — navegação, resumo, validação QR e histórico de acessos

### Modified Capabilities

- `visitantes`: correção do token QR, resposta enriquecida na validação, endpoints de consulta para portaria
- `frontend`: layout e rotas do grupo `(portaria)`, páginas implementadas vs placeholder atualizadas

## Impact

- **Papéis afetados:** porteiro (principal); morador/síndico (geração de QR — resposta passa a incluir token + imagem)
- **Tenant isolation:** logs e consultas filtrados por `condominio_id` do porteiro
- **Backend:** `qr_service.py`, `visitantes.py`, novo `portaria.py`, schemas, possível migration em `acessos_qr`
- **Frontend:** `(portaria)/layout.tsx`, novas páginas, `PortariaNav` → sidebar, services
- **Redis:** não afetado
- **Migrations:** provável coluna `token_acesso` em `acessos_qr` (ou redefinição semântica de `codigo_qr`)
