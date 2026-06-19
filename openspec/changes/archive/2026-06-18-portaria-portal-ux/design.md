## Context

Hoje o porteiro acessa `/portaria` — uma página escura com input manual. O layout `(portaria)` tem header mínimo (`PortariaNav` só com logout). A validação chama `POST /api/v1/visitantes/validar-qr`, mas o `QRCodeService` grava a **imagem base64** em `codigo_qr` enquanto a validação busca pelo **texto colado** — incompatível com o token UUID codificado no QR.

Moradores/síndicos ainda não têm UI completa em `/visitors` para gerar QR; portaria precisa funcionar end-to-end quando o QR for gerado via API/Swagger.

## Goals / Non-Goals

**Goals:**
- Portal portaria navegável, profissional e extensível
- Validação QR confiável (token persistido, lookup correto)
- Feedback rico na portaria (visitante, unidade, permitido/negado)
- Histórico recente de acessos para o porteiro
- Manter RBAC: rotas `/portaria/*` exclusivas de `porteiro`

**Non-Goals:**
- Leitor de câmera nativo / PWA (fase 2; preparar UI com botão "Escanear" desabilitado ou via input)
- CRUD de visitantes pelo porteiro (continua com morador/síndico)
- Encomendas, veículos, ocorrências (apenas slots na nav "Em breve")
- App mobile nativo

## Decisions

### Layout com sidebar (padrão Condora)

Reutilizar padrão do `Sidebar` do dashboard, variante `portaria`:
- Início → `/portaria`
- Validar QR → `/portaria/validar`
- Acessos → `/portaria/acessos`
- Itens futuros desabilitados (Encomendas, Veículos)

Alternativa descartada: tabs no header — não escala com muitas funções.

### Token de acesso separado da imagem QR

- Adicionar coluna `token_acesso` (UUID, unique, indexed) em `acessos_qr`
- QR encode apenas o `token_acesso` (string UUID)
- `codigo_qr` passa a armazenar imagem base64 **ou** imagem gerada on-the-fly na resposta — preferir gerar na resposta e deprecar armazenar imagem
- `validar_qr` busca por `token_acesso == codigo` recebido

Migration Alembic `003_add_token_acesso_qr`.

### Router `/api/v1/portaria`

Endpoints exclusivos do porteiro (`require_porteiro`):
- `GET /portaria/resumo` — contadores do dia (permitidos, negados)
- `GET /portaria/acessos-recentes` — últimos N `LogAcesso` do condomínio

Evita poluir `visitantes.py` e deixa claro o bounded context da portaria.

### Resposta enriquecida na validação

`ValidarQRResponse` com:
```json
{
  "valido": true,
  "visitante": { "nome": "...", "cpf": "..." },
  "unidade": { "numero": "101", "bloco": "Bloco A" },
  "motivo": null
}
```

Join em `AcessoQR` → `Visitante`, `Unidade`, `Bloco` no service.

### Visual da portaria

Migrar de tema `slate-900` full-dark para layout claro consistente (`bg-gray-50`, cards brancos) como dashboard — melhor legibilidade em monitores de portaria e alinhamento com Condora.

## Risks / Trade-offs

- **[Migration dados existentes]** QR antigos com base64 em `codigo_qr` deixam de validar → Mitigação: ambiente MVP/dev; migration limpa ou invalida registros antigos
- **[Sem câmera]** Porteiro continua colando código → Mitigação: input grande + suporte a scanner USB (keyboard wedge) que preenche o campo
- **[Visitantes UI pendente]** Teste end-to-end depende de Swagger → Mitigação: incluir seed/script de QR de teste na verificação manual

## Migration Plan

1. Alembic `003`: `token_acesso` UUID unique em `acessos_qr`
2. Deploy backend com novo service
3. Deploy frontend com novas rotas; redirect `/portaria` antigo → dashboard portaria
4. Rollback: reverter frontend; backend mantém coluna nullable

## Open Questions

- Incluir botão "Nova validação" com auto-focus após sucesso? (recomendado: sim)
- Limite de acessos recentes: 20 ou 50? (default 20)

## Follow-up (pós-arquivo)

- **Leitura de QR por câmera** — validado manualmente em 2026-06-19: colar token UUID funciona end-to-end; **leitura/scan da imagem QR ainda não implementada** (câmera web ou scanner óptico decodificando o PNG). Próxima change sugerida: `portaria-qr-scanner`.
- **Portal morador** — entregue fora desta change: sidebar em `/minha-unidade`, visitantes em `/minha-unidade/visitantes`. Atualizar spec `frontend` no sync.
