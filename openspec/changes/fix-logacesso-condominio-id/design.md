## Context

Migration `002` adicionou `condominio_id` em `logs_acesso`. Os models `Morador` e `Visitante` já foram atualizados no PR #4, mas `LogAcesso` ficou pendente. O endpoint `validar_qrcode` em `visitantes.py` já passa `condominio_id=_porteiro.condominio_id` ao criar o log.

## Goals / Non-Goals

**Goals:**
- Alinhar o model ORM `LogAcesso` com o schema do banco
- Permitir persistência de logs na validação de QR sem erro
- Manter consistência com `Morador` e `Visitante` (mesmo padrão de coluna)

**Non-Goals:**
- Nova migration (coluna já existe)
- Alterações no frontend
- Endpoints novos ou mudança de contrato da API
- Backfill de dados legados

## Decisions

### 1. Replicar padrão de `Visitante.condominio_id`

Adicionar em `LogAcesso`:

```python
condominio_id: Mapped[uuid.UUID | None] = mapped_column(
    UUID(as_uuid=True), ForeignKey("condominios.id"), nullable=True, index=True
)
```

**Rationale:** Mesmo padrão usado em `Morador` e `Visitante`. Nullable porque logs antigos ou casos edge podem não ter tenant.

**Alternativa rejeitada:** Nova migration — desnecessária, coluna já existe na `002`.

### 2. Não alterar `visitantes.py`

O endpoint já está correto. O bug é exclusivamente no model.

## Risks / Trade-offs

| Risco | Mitigação |
|-------|-----------|
| `create_all` em dev pode divergir de Alembic | Documentado; produção usa `alembic upgrade head` |
| Logs sem `condominio_id` em dados antigos | Coluna nullable; novos logs sempre preenchidos pelo porteiro |

## Migration Plan

1. Aplicar alteração no model
2. Reiniciar backend
3. Testar `POST /api/v1/visitantes/validar-qr` como porteiro
4. Rollback: reverter commit do model (sem impacto em schema)

## Open Questions

Nenhuma — escopo fechado.
