# Design

## Context

Ver proposal.md — Why. O fluxo visitante → QR → validar já existe e tem testes por regra. Não há logger de aplicação nas rotas. O README ainda se chama Condomínio Digital e lista a Fase 1 como candidata.

## Goals / Non-Goals

**Goals:**

- Um teste só, de ponta a ponta, do fluxo feliz, dentro de 5 segundos.
- Log de aplicação sem CPF, senha ou JWT, mesmo se alguém logar o valor depois.
- Docs de pronto alinhados ao que o código faz.

**Non-Goals:**

- Medir a portaria num browser ou num hardware real.
- Endpoint novo, migration ou mudança de resposta da API.
- Apagar a seção de como subir o Docker.

## Decisions

1. **O smoke usa a API, não a câmera.** Cria o visitante, gera o QR e o porteiro do mesmo condomínio valida o `token_acesso`. Confere `valido`, CPF mascarado e um `logs_acesso` permitido. O relógio cobre só o `POST` de validação.
2. **Filtro no logger raiz, na importação do `main`.** `redigir` troca CPF (com ou sem pontuação), `password`/`senha`/`senha_hash` e JWT (`eyJ...`) por marcadores. O teste unitário passa uma linha com os três. O login continua sem logar senha; o filtro é a rede.
3. **Checklist marcado com o que o código já prova.** Cross-tenant, logout com blacklist, `public_id` e máscara de CPF já têm teste. O smoke e o filtro fecham os dois itens que faltavam. A Fase 1 do roadmap sai de "candidato". Veículos e câmera saem da Fase 2 do README, porque já estão na Fase 1.

## Risks / Trade-offs

- [O filtro mexe na mensagem do log] → só quando acha o padrão. Não esconde o restante da linha.
- [5 segundos no teste local não é o balcão] → é o critério automatizável da seção 7. Não promete rede nem câmera.

## Migration Plan

Nenhuma.

## Open Questions

_Nenhuma._
