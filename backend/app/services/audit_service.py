"""Registro das ações de admin que atravessam condomínio (D-16)."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import AuditLog, Morador


async def registrar_acao_admin(
    db: AsyncSession,
    ator: Morador | None,
    acao: str,
    *,
    condominio_id: uuid.UUID | None = None,
    recurso_public_id: uuid.UUID | None = None,
) -> AuditLog | None:
    if ator is None or ator.tipo != "admin":
        return None
    log = AuditLog(
        ator_id=ator.id,
        acao=acao,
        condominio_id=condominio_id,
        recurso_public_id=recurso_public_id,
    )
    db.add(log)
    await db.flush()
    return log
