"""
Endpoints de visitantes e geração de QR Code de acesso.
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_porteiro, require_residente
from app.db.database import get_db
from app.models.models import LogAcesso, Morador, Visitante
from app.schemas.schemas import AcessoQRCreate, AcessoQRResponse, VisitanteCreate, VisitanteResponse
from app.services.qr_service import QRCodeService

router = APIRouter(prefix="/visitantes", tags=["Visitantes & Acesso QR"])


class ValidarQRRequest(BaseModel):
    codigo: str


@router.post("/", response_model=VisitanteResponse, status_code=status.HTTP_201_CREATED)
async def cadastrar_visitante(
    dados: VisitanteCreate,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(get_current_user),
):
    visitante = Visitante(**dados.model_dump(), condominio_id=usuario.condominio_id)
    db.add(visitante)
    await db.flush()
    await db.refresh(visitante)
    return visitante


@router.get("/", response_model=list[VisitanteResponse])
async def listar_visitantes(
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(get_current_user),
):
    query = select(Visitante)
    if usuario.tipo != "admin":
        query = query.where(Visitante.condominio_id == usuario.condominio_id)
    resultado = await db.execute(query)
    return resultado.scalars().all()


@router.post("/{visitante_id}/qrcode", response_model=AcessoQRResponse, status_code=status.HTTP_201_CREATED)
async def gerar_qrcode(
    visitante_id: uuid.UUID,
    dados: AcessoQRCreate,
    db: AsyncSession = Depends(get_db),
    morador: Morador = Depends(require_residente),
):
    if morador.unidade_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Usuário sem unidade vinculada não pode autorizar visitas",
        )

    resultado = await db.execute(select(Visitante).where(Visitante.id == visitante_id))
    visitante = resultado.scalar_one_or_none()

    if not visitante:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Visitante não encontrado")

    acesso = await QRCodeService.criar_acesso_qr(db, dados, morador.id)
    await db.refresh(acesso)
    return acesso


@router.post("/validar-qr")
async def validar_qrcode(
    body: ValidarQRRequest,
    db: AsyncSession = Depends(get_db),
    _porteiro: Morador = Depends(require_porteiro),
):
    resultado = await QRCodeService.validar_qr(db, body.codigo)

    log = LogAcesso(
        condominio_id=_porteiro.condominio_id,
        visitante_id=resultado.get("visitante_id"),
        tipo_acesso="qr_code",
        direcao="entrada",
        status="permitido" if resultado["valido"] else "negado",
        observacao=resultado.get("motivo"),
    )
    db.add(log)
    await db.flush()

    return resultado
