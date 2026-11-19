"""Endpoints administrativos: bootstrap e gestão de tipos."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import get_settings
from app.api.v1.endpoints.moradores import resposta_morador
from app.core.deps import require_admin
from app.core.identidade import por_public_id
from app.core.roles import TIPOS_COM_UNIDADE, TIPOS_SO_COM_CONDOMINIO
from app.core.security import hash_password
from app.db.database import get_db
from app.models.models import Morador
from app.schemas.schemas import AdminSetupRequest, MoradorResponse, TipoUpdateRequest
from app.services.audit_service import registrar_acao_admin

router = APIRouter(prefix="/admin", tags=["Administração"])
settings = get_settings()


@router.post("/setup", response_model=MoradorResponse, status_code=status.HTTP_201_CREATED)
async def setup_primeiro_admin(dados: AdminSetupRequest, db: AsyncSession = Depends(get_db)):
    """Cria o primeiro admin quando o banco ainda não tem administradores."""
    if not settings.SETUP_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="SETUP_KEY não configurada no servidor (.env)",
        )
    if dados.setup_key != settings.SETUP_KEY:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Setup key inválida")

    count = await db.execute(
        select(func.count()).select_from(Morador).where(Morador.tipo == "admin")
    )
    if count.scalar_one() > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Já existe um administrador cadastrado",
        )

    existente = await db.execute(select(Morador).where(Morador.email == str(dados.email)))
    if existente.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="E-mail já cadastrado")

    admin = Morador(
        unidade_id=None,
        nome=dados.nome,
        cpf="00000000000",
        email=str(dados.email),
        tipo="admin",
        senha_hash=hash_password(dados.password),
    )
    db.add(admin)
    await db.flush()
    await db.refresh(admin)
    return await resposta_morador(db, admin)


@router.patch("/moradores/{public_id}/tipo", response_model=MoradorResponse)
async def alterar_tipo_morador(
    public_id: uuid.UUID,
    dados: TipoUpdateRequest,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    morador = await por_public_id(db, Morador, public_id)
    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    if dados.tipo == "admin":
        morador.unidade_id = None
    elif dados.tipo in TIPOS_SO_COM_CONDOMINIO:
        if morador.condominio_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{dados.tipo.capitalize()} precisa de condominio_id",
            )
        morador.unidade_id = None
    elif dados.tipo in TIPOS_COM_UNIDADE and morador.unidade_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Morador e síndico precisam de unidade_id",
        )

    morador.tipo = dados.tipo
    await db.flush()
    await db.refresh(morador)
    await registrar_acao_admin(
        db,
        _admin,
        "morador.trocar_tipo",
        condominio_id=morador.condominio_id,
        recurso_public_id=morador.public_id,
    )
    return await resposta_morador(db, morador)
