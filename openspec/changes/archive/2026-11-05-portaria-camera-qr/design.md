# Design

## Context

Ver proposal.md — Why. A página `/portaria/validar` já chama `portariaService.validarQR`, que faz `POST /api/v1/visitantes/validar-qr`. O QR gerado contém só o UUID de `token_acesso`. A API já devolve `valido` e `motivo` (`QR Code já foi utilizado`, `QR Code expirado`, e os demais).

## Goals / Non-Goals

**Goals:**

- Ler o QR pela câmera e enviar o mesmo token que o campo manual já envia.
- Manter a validação se a câmera for recusada ou não existir.

**Non-Goals:**

- Mudar o endpoint, o conteúdo do QR ou o papel que valida.
- Aceitar upload de imagem no lugar da câmera.
- JWT, Redis ou migration.

## Decisions

1. **Biblioteca `html5-qrcode`, classe `Html5Qrcode`.** Ela abre `getUserMedia` e devolve o texto do QR. O widget `Html5QrcodeScanner` foi descartado: ele traz upload de arquivo e uma UI própria. A câmera traseira (`facingMode: "environment"`) é a padrão da portaria.
2. **Import dinâmico, só no cliente.** O módulo toca `window`. A página continua `"use client"` e o scanner sobe dentro de `useEffect`.
3. **Só um UUID vira chamada.** `tokenDoQr` extrai o UUID do texto lido. QR que não é token de acesso é ignorado. O campo manual continua enviando o que o porteiro colou, para o backend responder "Código inválido".
4. **O mesmo token não é reenviado** enquanto a câmera não ler outro. Isso segura o quadro repetido do mesmo QR. Um token novo dispara o `validar` que a página já tem. Enquanto a requisição corre, a câmera pausa.
5. **Câmera indisponível não esconde o formulário.** `NotAllowedError` e ausência de dispositivo mostram um aviso curto. O input e o botão permanecem.
6. **O feedback classifica o `motivo` que a API já manda.** Permitido, "já foi utilizado" e "expirado" ganham título próprio. Qualquer outra negativa continua "Acesso negado" e mostra o `motivo`. A função é pura e testada; a câmera não entra no teste.

## Risks / Trade-offs

- [Câmera exige contexto seguro] → em local funciona em `localhost`. Fora disso, HTTPS. O campo manual cobre o resto.
- [O mesmo QR parado na lente] → ignorado até outro token. Para repetir o mesmo código, o porteiro cola no campo.
- [Volume anônimo de `node_modules` no Compose] → a imagem do frontend precisa ser reconstruída depois da dependência nova.

## Migration Plan

Nenhuma de banco. Deploy é o frontend.

## Open Questions

_Nenhuma._
