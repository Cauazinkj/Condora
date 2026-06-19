"""Endpoints da portaria — resumo e histórico de acessos."""
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import require_porteiro
from app.db.database import get_db
from app.models.models import LogAcesso, Morador, Visitante
from app.schemas.schemas import PortariaAcessoRecente, PortariaResumoResponse

router = APIRouter(prefix="/portaria", tags=["Portaria"])


def _inicio_do_dia_utc() -> datetime:
    agora = datetime.now(timezone.utc)
    return agora.replace(hour=0, minute=0, second=0, microsecond=0)


@router.get("/resumo", response_model=PortariaResumoResponse)
async def resumo_portaria(
    db: AsyncSession = Depends(get_db),
    porteiro: Morador = Depends(require_porteiro),
):
    inicio = _inicio_do_dia_utc()
    filtro_base = [
        LogAcesso.condominio_id == porteiro.condominio_id,
        LogAcesso.data_hora >= inicio,
    ]

    permitidos = await db.scalar(
        select(func.count())
        .select_from(LogAcesso)
        .where(*filtro_base, LogAcesso.status == "permitido")
    )
    negados = await db.scalar(
        select(func.count())
        .select_from(LogAcesso)
        .where(*filtro_base, LogAcesso.status == "negado")
    )

    return PortariaResumoResponse(
        permitidos_hoje=permitidos or 0,
        negados_hoje=negados or 0,
    )


@router.get("/acessos-recentes", response_model=list[PortariaAcessoRecente])
async def acessos_recentes(
    db: AsyncSession = Depends(get_db),
    porteiro: Morador = Depends(require_porteiro),
    limit: int = Query(default=20, ge=1, le=50),
):
    result = await db.execute(
        select(LogAcesso)
        .where(LogAcesso.condominio_id == porteiro.condominio_id)
        .options(selectinload(LogAcesso.visitante))
        .order_by(LogAcesso.data_hora.desc())
        .limit(limit)
    )
    logs = result.scalars().all()

    return [
        PortariaAcessoRecente(
            id=log.id,
            data_hora=log.data_hora,
            status=log.status,
            observacao=log.observacao,
            visitante_nome=log.visitante.nome if log.visitante else None,
            tipo_acesso=log.tipo_acesso,
        )
        for log in logs
    ]
