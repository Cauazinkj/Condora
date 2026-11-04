"""Endpoints de condomínios, blocos e unidades."""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import require_admin, require_gestao
from app.core.roles import TIPOS_GESTAO
from app.db.database import get_db
from app.models.models import Bloco, Condominio, Morador, Unidade
from app.schemas.schemas import (
    BlocoCreate,
    BlocoResponse,
    BlocoWithUnidadesResponse,
    CondominioCreate,
    CondominioOnboardRequest,
    CondominioOnboardResponse,
    CondominioResponse,
    UnidadeBrief,
    UnidadeCreate,
    UnidadeListItem,
    UnidadeResponse,
)

router = APIRouter(tags=["Condomínios"])


async def _get_bloco_or_404(bloco_id: uuid.UUID, db: AsyncSession) -> Bloco:
    bloco = await db.get(Bloco, bloco_id)
    if not bloco:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bloco não encontrado")
    return bloco


async def _assert_unidade_unica(bloco_id: uuid.UUID, numero: str, db: AsyncSession) -> None:
    result = await db.execute(
        select(Unidade).where(Unidade.bloco_id == bloco_id, Unidade.numero == numero)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Unidade {numero} já existe neste bloco",
        )


async def _assert_cnpj_unico(cnpj: str, db: AsyncSession) -> None:
    result = await db.execute(select(Condominio).where(Condominio.cnpj == cnpj))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="CNPJ já cadastrado")


@router.get("/condominios", response_model=list[CondominioResponse])
async def listar_condominios(
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    result = await db.execute(
        select(Condominio).where(Condominio.ativo.is_(True)).order_by(Condominio.nome)
    )
    return result.scalars().all()


@router.post("/condominios", response_model=CondominioResponse, status_code=status.HTTP_201_CREATED)
async def criar_condominio(
    dados: CondominioCreate,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    await _assert_cnpj_unico(dados.cnpj, db)
    condominio = Condominio(**dados.model_dump())
    db.add(condominio)
    await db.flush()
    await db.refresh(condominio)
    return condominio


@router.post(
    "/condominios/onboard",
    response_model=CondominioOnboardResponse,
    status_code=status.HTTP_201_CREATED,
)
async def onboard_condominio(
    dados: CondominioOnboardRequest,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    await _assert_cnpj_unico(dados.condominio.cnpj, db)

    condominio = Condominio(**dados.condominio.model_dump())
    db.add(condominio)
    await db.flush()

    bloco = Bloco(
        condominio_id=condominio.id,
        nome=dados.bloco_nome,
        total_andares=dados.bloco_andares,
    )
    db.add(bloco)
    await db.flush()

    unidade = Unidade(
        bloco_id=bloco.id,
        numero=dados.unidade_numero,
        tipo=dados.unidade_tipo,
        andar=dados.unidade_andar,
    )
    db.add(unidade)
    await db.flush()
    await db.refresh(condominio)
    await db.refresh(bloco)
    await db.refresh(unidade)

    return CondominioOnboardResponse(condominio=condominio, bloco=bloco, unidade=unidade)


@router.get("/condominios/{condominio_id}/blocos", response_model=list[BlocoWithUnidadesResponse])
async def listar_blocos(
    condominio_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    condominio = await db.get(Condominio, condominio_id)
    if not condominio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Condomínio não encontrado")

    result = await db.execute(
        select(Bloco)
        .where(Bloco.condominio_id == condominio_id)
        .options(selectinload(Bloco.unidades))
        .order_by(Bloco.nome)
    )
    blocos = result.scalars().all()

    return [
        BlocoWithUnidadesResponse(
            id=b.id,
            condominio_id=b.condominio_id,
            nome=b.nome,
            total_andares=b.total_andares,
            unidades=[
                UnidadeBrief(id=u.id, numero=u.numero, andar=u.andar, tipo=u.tipo) for u in b.unidades
            ],
        )
        for b in blocos
    ]


@router.post(
    "/condominios/{condominio_id}/blocos",
    response_model=BlocoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def criar_bloco(
    condominio_id: uuid.UUID,
    dados: BlocoCreate,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    condominio = await db.get(Condominio, condominio_id)
    if not condominio:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Condomínio não encontrado")

    bloco = Bloco(condominio_id=condominio_id, **dados.model_dump())
    db.add(bloco)
    await db.flush()
    await db.refresh(bloco)
    return bloco


@router.post(
    "/blocos/{bloco_id}/unidades",
    response_model=UnidadeResponse,
    status_code=status.HTTP_201_CREATED,
)
async def criar_unidade(
    bloco_id: uuid.UUID,
    dados: UnidadeCreate,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    await _get_bloco_or_404(bloco_id, db)
    await _assert_unidade_unica(bloco_id, dados.numero, db)

    unidade = Unidade(bloco_id=bloco_id, **dados.model_dump())
    db.add(unidade)
    await db.flush()
    await db.refresh(unidade)
    return unidade


@router.get("/unidades", response_model=list[UnidadeListItem])
async def listar_unidades(
    condominio_id: Optional[uuid.UUID] = Query(None),
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(require_gestao),
):
    if usuario.tipo in TIPOS_GESTAO:
        if usuario.condominio_id is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Usuário sem condomínio vinculado",
            )
        condominio_id = usuario.condominio_id

    stmt = (
        select(Unidade, Bloco, Condominio)
        .join(Bloco, Unidade.bloco_id == Bloco.id)
        .join(Condominio, Bloco.condominio_id == Condominio.id)
        .order_by(Condominio.nome, Bloco.nome, Unidade.numero)
    )
    if condominio_id:
        stmt = stmt.where(Condominio.id == condominio_id)

    result = await db.execute(stmt)
    return [
        UnidadeListItem(
            id=u.id,
            numero=u.numero,
            andar=u.andar,
            tipo=u.tipo,
            bloco_id=b.id,
            bloco_nome=b.nome,
            condominio_id=c.id,
            condominio_nome=c.nome,
        )
        for u, b, c in result.all()
    ]
