"""
Endpoints de visitantes e geração de QR Code de acesso.
"""
import uuid
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cpf import mask_cpf
from app.core.deps import get_current_user, get_in_tenant_or_404, require_autoriza_visita, require_porteiro
from app.core.identidade import por_public_id
from app.db.database import get_db
from app.models.models import AcessoQR, Bloco, LogAcesso, Morador, Unidade, Visitante
from app.schemas.schemas import (
    AcessoQRCreate,
    AcessoQRResponse,
    ValidarQRResponse,
    ValidarQRUnidadeBrief,
    ValidarQRVisitanteBrief,
    VisitanteCreate,
    VisitanteResponse,
)
from app.services.audit_service import registrar_acao_admin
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
    visitante = Visitante(
        **dados.model_dump(),
        condominio_id=usuario.condominio_id,
        registrado_por_id=usuario.id,
    )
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
        if usuario.condominio_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário sem condomínio vinculado",
            )
        query = query.where(Visitante.condominio_id == usuario.condominio_id)
        if usuario.tipo == "morador":
            autorizados = select(AcessoQR.visitante_id).where(
                AcessoQR.morador_autorizador_id == usuario.id
            )
            query = query.where(
                or_(
                    Visitante.registrado_por_id == usuario.id,
                    Visitante.id.in_(autorizados),
                )
            )
    resultado = await db.execute(query)
    visitantes = resultado.scalars().all()
    await registrar_acao_admin(db, usuario, "visitante.listar")
    return [
        VisitanteResponse(
            public_id=visitante.public_id,
            nome=visitante.nome,
            cpf=mask_cpf(visitante.cpf),
            telefone=visitante.telefone,
            foto_url=visitante.foto_url,
            created_at=visitante.created_at,
        )
        for visitante in visitantes
    ]


@router.post("/{public_id}/qrcode", response_model=AcessoQRResponse, status_code=status.HTTP_201_CREATED)
async def gerar_qrcode(
    public_id: uuid.UUID,
    dados: AcessoQRCreate,
    db: AsyncSession = Depends(get_db),
    morador: Morador = Depends(require_autoriza_visita),
):
    if dados.valido_ate - dados.valido_de > timedelta(hours=24):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Validade do QR não pode passar de 24 horas",
        )

    visitante = await por_public_id(db, Visitante, public_id)
    get_in_tenant_or_404(
        morador,
        visitante,
        visitante.condominio_id if visitante else None,
        "Visitante não encontrado",
    )

    unidade_destino_id = None
    if dados.unidade_destino_public_id is not None:
        unidade = await por_public_id(db, Unidade, dados.unidade_destino_public_id)
        bloco = await db.get(Bloco, unidade.bloco_id) if unidade else None
        get_in_tenant_or_404(
            morador,
            bloco,
            bloco.condominio_id if bloco else None,
            "Unidade não encontrada",
        )
        unidade_destino_id = unidade.id

    acesso, imagem = await QRCodeService.criar_acesso_qr(
        db, dados, morador.id, visitante.id, unidade_destino_id
    )
    await registrar_acao_admin(
        db,
        morador,
        "visitante.gerar_qr",
        condominio_id=visitante.condominio_id,
        recurso_public_id=visitante.public_id,
    )

    return AcessoQRResponse(
        public_id=acesso.public_id,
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
    if porteiro.condominio_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário sem condomínio vinculado",
        )
    resultado = await QRCodeService.validar_qr(db, body.codigo, porteiro.condominio_id)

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
        visitante_public_id=resultado.get("visitante_public_id"),
        unidade_destino_public_id=resultado.get("unidade_destino_public_id"),
    )
