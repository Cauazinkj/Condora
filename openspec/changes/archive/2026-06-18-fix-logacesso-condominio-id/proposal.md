## Why

A migration `002` já adiciona `condominio_id` na tabela `logs_acesso`, e o endpoint de validação de QR já grava esse campo — mas o model SQLAlchemy `LogAcesso` não declara a coluna. Isso pode causar erro em runtime ao validar QR na portaria e deixa o ORM desalinhado do banco.

## What Changes

- Adicionar `condominio_id` (UUID, FK, index) ao model `LogAcesso` em `backend/app/models/models.py`
- Alinhar o model com a migration `002_add_condominio_id_tenant_isolation`
- Garantir que `POST /api/v1/visitantes/validar-qr` persiste logs sem erro

## Capabilities

### New Capabilities

_(nenhuma)_

### Modified Capabilities

- `tenancy`: reforçar que o model ORM de `LogAcesso` deve expor `condominio_id` de forma consistente com o schema do banco

## Impact

- **Código:** `backend/app/models/models.py`
- **API:** `POST /api/v1/visitantes/validar-qr` (porteiro) — deixa de falhar ao instanciar `LogAcesso`
- **Papéis afetados:** porteiro (validação QR)
- **Migrations:** nenhuma nova (coluna já existe na `002`)
- **Redis:** não afetado
- **Frontend:** não afetado
