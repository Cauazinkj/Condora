"""
Endpoints de moradores - CRUD completo.

Padrão REST usado:
  GET    /moradores       → listar todos (paginado)
  POST   /moradores       → criar novo
  GET    /moradores/{id}  → buscar um
  PATCH  /moradores/{id}  → atualizar parcialmente
  DELETE /moradores/{id}  → desativar (soft delete)

Por que PATCH e não PUT?
- PUT substitui o objeto inteiro (todos os campos obrigatórios)
- PATCH atualiza apenas os campos enviados (mais prático para updates parciais)
"""
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.database import get_db
from app.models.models import Morador
from app.schemas.schemas import MoradorCreate, MoradorResponse, MoradorUpdate
from app.core.security import hash_password

router = APIRouter(prefix="/moradores", tags=["Moradores"])


@router.post("/", response_model=MoradorResponse, status_code=status.HTTP_201_CREATED)
async def criar_morador(dados: MoradorCreate, db: AsyncSession = Depends(get_db)):
    """Cadastra um novo morador."""
    # Verifica se CPF ou email já existem
    resultado = await db.execute(
        select(Morador).where(
            (Morador.cpf == dados.cpf) | (Morador.email == str(dados.email))
        )
    )
    if resultado.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="CPF ou e-mail já cadastrado"
        )

    morador = Morador(
        unidade_id=dados.unidade_id,
        nome=dados.nome,
        cpf=dados.cpf,
        email=str(dados.email),
        telefone=dados.telefone,
        tipo=dados.tipo,
        senha_hash=hash_password(dados.password),  # Nunca salva a senha em texto puro
    )
    db.add(morador)
    await db.flush()
    await db.refresh(morador)
    return morador


@router.get("/", response_model=list[MoradorResponse])
async def listar_moradores(
    db: AsyncSession = Depends(get_db),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    ativo: Optional[bool] = Query(default=True),
    busca: Optional[str] = Query(default=None, description="Busca por nome ou CPF"),
):
    """Lista moradores com paginação e filtros."""
    query = select(Morador).where(Morador.ativo == ativo)

    if busca:
        query = query.where(
            Morador.nome.ilike(f"%{busca}%") | Morador.cpf.contains(busca)
        )

    query = query.offset((page - 1) * per_page).limit(per_page)
    resultado = await db.execute(query)
    return resultado.scalars().all()


@router.get("/{morador_id}", response_model=MoradorResponse)
async def buscar_morador(morador_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """Busca um morador pelo ID."""
    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    return morador


@router.patch("/{morador_id}", response_model=MoradorResponse)
async def atualizar_morador(
    morador_id: uuid.UUID,
    dados: MoradorUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Atualiza dados parciais de um morador."""
    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    # Atualiza apenas campos enviados (exclude_unset ignora campos não enviados)
    campos_atualizados = dados.model_dump(exclude_unset=True)
    for campo, valor in campos_atualizados.items():
        setattr(morador, campo, valor)

    await db.flush()
    await db.refresh(morador)
    return morador


@router.delete("/{morador_id}", status_code=status.HTTP_204_NO_CONTENT)
async def desativar_morador(morador_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    """
    Desativa um morador (soft delete).
    
    Por que não deletar de verdade?
    - Preserva histórico de acessos
    - Evita quebrar foreign keys
    - Permite reativar se necessário
    """
    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    morador.ativo = False
    await db.flush()
