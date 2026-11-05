"""Busca de recurso pelo identificador externo (D-10)."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession


async def por_public_id(db: AsyncSession, modelo, public_id: uuid.UUID):
    resultado = await db.execute(select(modelo).where(modelo.public_id == public_id))
    return resultado.scalar_one_or_none()
