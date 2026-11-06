# Proposal

## Why

O model `Veiculo` já tem placa e TAG, mas não há API nem tela. A spec `project` e a decisão D-02 incluem veículos no MVP, e a matriz RBAC já define quem cadastra, quem só consulta e quem vê os próprios.

## What Changes

- `GET`, `POST`, `PATCH` e `DELETE /api/v1/veiculos` identificam veículo e dono por `public_id`.
- Placa e TAG continuam únicas quando preenchidas. TAG vazia grava `null`.
- A listagem segue o tenant do morador dono: gestão e porteiro veem o condomínio, morador vê os próprios, admin vê todos.
- Porteiro não cria, edita nem desativa. Desativar é soft delete (`ativo=false`).
- Ação de admin sobre veículo grava `audit_logs`, sem placa nem TAG.
- `/veiculos` deixa de ser placeholder: lista, cadastra, edita e desativa.

## Capabilities

### New Capabilities

- `veiculos`: cadastro de veículo com placa e TAG, preso ao morador do mesmo condomínio, com leitura por papel.

### Modified Capabilities

- `frontend`: `/veiculos` passa de placeholder a página implementada.

## Impact

- **Papéis afetados:** `admin`, `gestor`, `sindico` (cadastro), `porteiro` (consulta), `morador` (os próprios).
- **Tenant isolation:** o condomínio é o do morador dono. Outro condomínio responde 404, igual a id inexistente. Sem coluna nova.
- **Redis, migrations:** nenhum. `public_id` e `tag_rfid` já existem.
- **Código:** schemas, endpoint, testes, types, service e a página `/veiculos`.
