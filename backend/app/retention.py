"""Expurgo de logs_acesso com mais de 6 meses (D-23)."""
import asyncio
import calendar
from datetime import datetime, timezone

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal, engine
from app.models.models import LogAcesso

MESES_RETENCAO = 6


def limite_retencao(agora: datetime, meses: int = MESES_RETENCAO) -> datetime:
    """Instante a partir do qual o log ainda fica. O que é anterior sai."""
    if agora.tzinfo is None:
        agora = agora.replace(tzinfo=timezone.utc)
    mes = agora.month - meses
    ano = agora.year
    while mes <= 0:
        mes += 12
        ano -= 1
    dia = min(agora.day, calendar.monthrange(ano, mes)[1])
    return agora.replace(year=ano, month=mes, day=dia)


async def expurgar_logs_acesso(db: AsyncSession, agora: datetime | None = None) -> int:
    corte = limite_retencao(agora or datetime.now(timezone.utc))
    resultado = await db.execute(delete(LogAcesso).where(LogAcesso.data_hora < corte))
    await db.flush()
    return resultado.rowcount or 0


def main() -> None:
    async def _rodar() -> int:
        try:
            async with AsyncSessionLocal() as session:
                apagados = await expurgar_logs_acesso(session)
                await session.commit()
                return apagados
        finally:
            await engine.dispose()

    print(asyncio.run(_rodar()))


if __name__ == "__main__":
    main()
