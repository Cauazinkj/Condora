"""
Endpoints de moradores - CRUD com RBAC.
"""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_admin, require_sindico
from app.core.security import hash_password
from app.db.database import get_db
from app.models.models import Morador
from app.schemas.schemas import MoradorCreate, MoradorResponse, MoradorUpdate

router = APIRouter(prefix="/moradores", tags=["Moradores"])


def _validar_unidade_para_tipo(tipo: str, unidade_id: uuid.UUID | None) -> None:
    if tipo in ("admin", "porteiro") and unidade_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin e porteiro não devem ter unidade_id",
        )
    if tipo in ("morador", "sindico") and unidade_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Morador e síndico precisam de unidade_id",
        )


@router.get("/me", response_model=MoradorResponse)
async def meu_perfil(usuario: Morador = Depends(get_current_user)):
    return usuario


@router.post("/", response_model=MoradorResponse, status_code=status.HTTP_201_CREATED)
async def criar_morador(
    dados: MoradorCreate,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    _validar_unidade_para_tipo(dados.tipo, dados.unidade_id)

    resultado = await db.execute(
        select(Morador).where(
            (Morador.cpf == dados.cpf) | (Morador.email == str(dados.email))
        )
    )
    if resultado.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="CPF ou e-mail já cadastrado",
        )

    morador = Morador(
        unidade_id=dados.unidade_id,
        nome=dados.nome,
        cpf=dados.cpf,
        email=str(dados.email),
        telefone=dados.telefone,
        tipo=dados.tipo,
        senha_hash=hash_password(dados.password),
    )
    db.add(morador)
    await db.flush()
    await db.refresh(morador)
    return morador


@router.get("/", response_model=list[MoradorResponse])
async def listar_moradores(
    db: AsyncSession = Depends(get_db),
    _user: Morador = Depends(require_sindico),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    ativo: Optional[bool] = Query(default=True),
    busca: Optional[str] = Query(default=None, description="Busca por nome ou CPF"),
):
    query = select(Morador).where(Morador.ativo == ativo)

    if busca:
        query = query.where(
            Morador.nome.ilike(f"%{busca}%") | Morador.cpf.contains(busca)
        )

    query = query.offset((page - 1) * per_page).limit(per_page)
    resultado = await db.execute(query)
    return resultado.scalars().all()


@router.get("/{morador_id}", response_model=MoradorResponse)
async def buscar_morador(
    morador_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(get_current_user),
):
    if usuario.tipo not in ("admin", "sindico") and usuario.id != morador_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão")

    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    return morador


@router.patch("/{morador_id}", response_model=MoradorResponse)
async def atualizar_morador(
    morador_id: uuid.UUID,
    dados: MoradorUpdate,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(get_current_user),
):
    if usuario.tipo != "admin" and usuario.id != morador_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão")

    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    campos_atualizados = dados.model_dump(exclude_unset=True)
    for campo, valor in campos_atualizados.items():
        setattr(morador, campo, valor)

    await db.flush()
    await db.refresh(morador)
    return morador


@router.delete("/{morador_id}", status_code=status.HTTP_204_NO_CONTENT)
async def desativar_morador(
    morador_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _admin: Morador = Depends(require_admin),
):
    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    morador.ativo = False
    await db.flush()
