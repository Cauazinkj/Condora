"""
Endpoints de visitantes e geração de QR Code de acesso.
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_current_user, require_porteiro, require_residente
from app.db.database import get_db
from app.models.models import LogAcesso, Morador, Unidade, Visitante
from app.schemas.schemas import (
    AcessoQRCreate,
    AcessoQRResponse,
    ValidarQRResponse,
    ValidarQRUnidadeBrief,
    ValidarQRVisitanteBrief,
    VisitanteCreate,
    VisitanteResponse,
)
from app.services.qr_service import QRCodeService

router = APIRouter(prefix="/visitantes", tags=["Visitantes & Acesso QR"])


class ValidarQRRequest(BaseModel):
    codigo: str


@router.post("", response_model=VisitanteResponse, status_code=status.HTTP_201_CREATED)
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


@router.get("", response_model=list[VisitanteResponse])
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
    unidade_destino_id = dados.unidade_destino_id

    if morador.tipo == "morador":
        if morador.unidade_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Usuário sem unidade vinculada não pode autorizar visitas",
            )
        unidade_destino_id = morador.unidade_id
    elif morador.unidade_id is None:
        unidade_result = await db.execute(
            select(Unidade)
            .where(Unidade.id == dados.unidade_destino_id)
            .options(selectinload(Unidade.bloco))
        )
        unidade = unidade_result.scalar_one_or_none()
        if not unidade:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unidade não encontrada")
        if unidade.bloco.condominio_id != morador.condominio_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unidade fora do seu condomínio")

    resultado = await db.execute(select(Visitante).where(Visitante.id == visitante_id))
    visitante = resultado.scalar_one_or_none()

    if not visitante:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Visitante não encontrado")

    dados_com_unidade = dados.model_copy(update={"unidade_destino_id": unidade_destino_id})
    acesso, imagem = await QRCodeService.criar_acesso_qr(db, dados_com_unidade, morador.id)

    return AcessoQRResponse(
        id=acesso.id,
        token_acesso=acesso.token_acesso,
        imagem_qr_base64=imagem,
        valido_de=acesso.valido_de,
        valido_ate=acesso.valido_ate,
        usado=acesso.usado,
        visitante=visitante,
    )


@router.post("/validar-qr", response_model=ValidarQRResponse)
async def validar_qrcode(
    body: ValidarQRRequest,
    db: AsyncSession = Depends(get_db),
    porteiro: Morador = Depends(require_porteiro),
):
    resultado = await QRCodeService.validar_qr(db, body.codigo)

    visitante_id = resultado.get("visitante_id")
    if visitante_id and isinstance(visitante_id, uuid.UUID):
        pass
    elif visitante_id:
        try:
            visitante_id = uuid.UUID(str(visitante_id))
        except ValueError:
            visitante_id = None

    log = LogAcesso(
        condominio_id=porteiro.condominio_id,
        visitante_id=visitante_id,
        tipo_acesso="qr_code",
        direcao="entrada",
        status="permitido" if resultado["valido"] else "negado",
        observacao=resultado.get("motivo"),
    )
    db.add(log)
    await db.flush()

    visitante_data = resultado.get("visitante")
    unidade_data = resultado.get("unidade")

    return ValidarQRResponse(
        valido=resultado["valido"],
        motivo=resultado.get("motivo"),
        visitante=ValidarQRVisitanteBrief(**visitante_data) if visitante_data else None,
        unidade=ValidarQRUnidadeBrief(**unidade_data) if unidade_data else None,
        visitante_id=resultado.get("visitante_id"),
        unidade_destino_id=resultado.get("unidade_destino_id"),
    )
