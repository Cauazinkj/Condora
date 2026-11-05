# Design

## Context

Ver proposal.md — Why. `POST /visitantes` grava `condominio_id` de quem cadastrou e mais nada. `AcessoQR.morador_autorizador_id` já guarda quem gerou o QR.

## Goals / Non-Goals

**Goals:**

- Morador lista união de "cadastrei" e "autorizei", dentro do próprio condomínio.
- Visitante já existente não quebra o upgrade.

**Non-Goals:**

- Seeder ou backfill. Autor de linha antiga é desconhecido; inventar um usuário seria dado falso.
- CPF obrigatório, unidade opcional e teto de 24h (C5).
- Expor `registrado_por_id` na resposta da API.

## Decisions

1. **Coluna nula, `ON DELETE SET NULL`.** Soft delete não apaga o morador. Se um dia a linha sumir, o visitante permanece. Alternativa descartada: `NOT NULL` com seeder — não existe autor verdadeiro para preencher.
2. **Listagem do morador:** `registrado_por_id = eu` OU `id` está em `acessos_qr.morador_autorizador_id = eu`, e `condominio_id` do visitante é o dele. Gestor, síndico e porteiro continuam no filtro por condomínio. Admin continua sem filtro.
3. **Quem cadastra grava a si mesmo**, inclusive porteiro e gestor. O campo serve à listagem do morador; para os outros papéis ele só fica registrado.

## Risks / Trade-offs

- [Visitante antigo sem autor some da lista do morador] → ele continua visível para a gestão e para quem gerar um QR dele. Não há seeder que recupere o autor.
- [Morador autoriza visitante de outro condomínio] → a C4 já responde 404 nessa geração. A listagem ainda exige o mesmo `condominio_id`.

## Migration Plan

`alembic upgrade head` adiciona a coluna. Downgrade remove índice, FK e coluna. Nenhum dado é reescrito.

## Open Questions

_Nenhuma._
