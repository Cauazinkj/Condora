"""
Endpoints de visitantes e geração de QR Code de acesso.
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.models.models import Visitante, LogAcesso
from app.schemas.schemas import VisitanteCreate, VisitanteResponse, AcessoQRCreate, AcessoQRResponse
from app.services.qr_service import QRCodeService

router = APIRouter(prefix="/visitantes", tags=["Visitantes & Acesso QR"])


@router.post("/", response_model=VisitanteResponse, status_code=status.HTTP_201_CREATED)
async def cadastrar_visitante(dados: VisitanteCreate, db: AsyncSession = Depends(get_db)):
    """Cadastra um novo visitante."""
    visitante = Visitante(**dados.model_dump())
    db.add(visitante)
    await db.flush()
    await db.refresh(visitante)
    return visitante


@router.get("/", response_model=list[VisitanteResponse])
async def listar_visitantes(db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(select(Visitante))
    return resultado.scalars().all()


@router.post("/{visitante_id}/qrcode", response_model=AcessoQRResponse, status_code=status.HTTP_201_CREATED)
async def gerar_qrcode(
    visitante_id: uuid.UUID,
    dados: AcessoQRCreate,
    db: AsyncSession = Depends(get_db),
    # TODO: extrair morador_id do JWT (próxima etapa)
    morador_id: uuid.UUID = None,
):
    """
    Gera um QR Code temporário para o visitante acessar o condomínio.
    O morador autoriza via app, o visitante apresenta o QR na portaria.
    """
    resultado = await db.execute(select(Visitante).where(Visitante.id == visitante_id))
    visitante = resultado.scalar_one_or_none()

    if not visitante:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Visitante não encontrado")

    acesso = await QRCodeService.criar_acesso_qr(db, dados, morador_id)
    await db.refresh(acesso)
    return acesso


@router.post("/validar-qr")
async def validar_qrcode(codigo: str, db: AsyncSession = Depends(get_db)):
    """
    Endpoint usado pela portaria para validar um QR Code.
    Registra o acesso no log automaticamente.
    """
    resultado = await QRCodeService.validar_qr(db, codigo)

    # Registra o evento no log de acessos (seja válido ou não)
    log = LogAcesso(
        visitante_id=resultado.get("visitante_id"),
        tipo_acesso="qr_code",
        direcao="entrada",
        status="permitido" if resultado["valido"] else "negado",
        observacao=resultado.get("motivo"),
    )
    db.add(log)
    await db.flush()

    return resultado
