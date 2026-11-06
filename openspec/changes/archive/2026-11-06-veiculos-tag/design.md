# Design

## Context

Ver proposal.md — Why. A tabela `veiculos` já tem `public_id`, `morador_id`, `placa` única, `tag_rfid` única e `ativo`. O schema `VeiculoResponse` ainda expõe `id` e `morador_id`, e nenhum endpoint o usa. A spec `tenancy` não pede `condominio_id` nesta tabela.

## Goals / Non-Goals

**Goals:**

- CRUD por `public_id`, com o isolamento e os papéis que a matriz já descreve.
- A página de gestão opera essa API.

**Non-Goals:**

- Migration. TAG e `public_id` já estão no banco. O condomínio não é copiado para o veículo.
- Tela do morador em `/minha-unidade` e tela do porteiro. A API atende esses papéis; o menu não abre `/veiculos` para eles.
- Leitura de TAG na portaria e log de acesso veicular.

## Decisions

1. **O tenant é o `condominio_id` do morador dono.** Listar e buscar fazem join com `moradores`. Coluna duplicada foi descartada: ela pode divergir se o morador mudar de condomínio.
2. **Corpo e resposta usam `public_id`.** `POST` recebe `morador_public_id`. A resposta traz `public_id`, `morador_public_id`, `morador_nome` e `unidade_resumo` (bloco e apartamento, só quando o dono tem unidade). Sem `id` nem `morador_id`.
3. **TAG vazia vira `null`.** O unique do PostgreSQL permite vários nulos. Placa é obrigatória, em maiúsculas, sem espaço nas pontas. Placa ou TAG repetida responde 409.
4. **Papéis.** Gestão e admin escrevem em qualquer morador do tenant (admin, em qualquer condomínio). Morador escreve só no próprio: outro morador do mesmo condomínio é 403; de outro condomínio é 404. Porteiro lê o condomínio e recebe 403 na escrita antes da consulta. Quem não é admin e não tem `condominio_id` recebe 403 na listagem.
5. **Soft delete.** `DELETE` põe `ativo=false`. A listagem padrão esconde inativo.
6. **Audit só de admin**, pelo `registrar_acao_admin` que já existe. Listar tudo grava `condominio_id` nulo. Criar, ler, atualizar e desativar gravam o condomínio do dono e o `public_id` do veículo. A linha não leva placa nem TAG.

## Risks / Trade-offs

- [Placa única no banco inteiro] → dois condomínios não cadastram a mesma placa. O 409 não diz em qual condomínio ela está. É o mesmo critério já usado para e-mail de morador.
- [Morador e porteiro sem tela] → a matriz da API fica coberta por teste. A página desta change é a de gestão, que é a rota que o menu já mostra.

## Migration Plan

Nenhuma.

## Open Questions

_Nenhuma._
