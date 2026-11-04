import uuid
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, require_gestao
from app.core.roles import TIPOS_COM_UNIDADE, TIPOS_GESTAO, TIPOS_SO_COM_CONDOMINIO
from app.core.security import hash_password
from app.db.database import get_db
from app.models.models import Bloco, Morador, Unidade
from app.schemas.schemas import MoradorCreate, MoradorResponse, MoradorUpdate

router = APIRouter(prefix="/moradores", tags=["Moradores"])


def _validar_unidade_para_tipo(
    tipo: str,
    unidade_id: uuid.UUID | None,
    condominio_id: uuid.UUID | None,
) -> None:
    if tipo == "admin" and unidade_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admin não deve ter unidade_id",
        )
    if tipo in TIPOS_SO_COM_CONDOMINIO:
        papel = tipo.capitalize()
        if unidade_id is not None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{papel} não deve ter unidade_id",
            )
        if condominio_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"{papel} precisa de condominio_id",
            )
    if tipo in TIPOS_COM_UNIDADE and unidade_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Morador e síndico precisam de unidade_id",
        )


async def _resolver_condominio_id(
    tipo: str,
    unidade_id: uuid.UUID | None,
    condominio_id_input: uuid.UUID | None,
    db: AsyncSession,
) -> uuid.UUID | None:
    if tipo in TIPOS_COM_UNIDADE:
        unidade = await db.get(Unidade, unidade_id)
        if not unidade:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unidade não encontrada")
        bloco = await db.get(Bloco, unidade.bloco_id)
        if not bloco:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bloco não encontrado")
        return bloco.condominio_id
    if tipo in TIPOS_SO_COM_CONDOMINIO:
        return condominio_id_input
    return None


def _mesmo_condominio(usuario: Morador, alvo: Morador) -> bool:
    if usuario.tipo == "admin":
        return True
    return usuario.condominio_id == alvo.condominio_id


def _exigir_condominio(usuario: Morador) -> uuid.UUID:
    if usuario.condominio_id is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Usuário sem condomínio vinculado",
        )
    return usuario.condominio_id


@router.get("/me", response_model=MoradorResponse)
async def meu_perfil(usuario: Morador = Depends(get_current_user)):
    return usuario


@router.post("", response_model=MoradorResponse, status_code=status.HTTP_201_CREATED)
async def criar_morador(
    dados: MoradorCreate,
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(require_gestao),
):
    condominio_informado = dados.condominio_id
    if usuario.tipo != "admin":
        if dados.tipo == "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Apenas admin cria usuários admin",
            )
        # Gestão só cria no próprio condomínio, ignorando o que vier no corpo.
        condominio_informado = _exigir_condominio(usuario)

    _validar_unidade_para_tipo(dados.tipo, dados.unidade_id, condominio_informado)

    condominio_id = await _resolver_condominio_id(
        dados.tipo, dados.unidade_id, condominio_informado, db
    )
    if usuario.tipo != "admin" and condominio_id != usuario.condominio_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Unidade não encontrada")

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
        condominio_id=condominio_id,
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


@router.get("", response_model=list[MoradorResponse])
async def listar_moradores(
    db: AsyncSession = Depends(get_db),
    usuario: Morador = Depends(require_gestao),
    page: int = Query(default=1, ge=1),
    per_page: int = Query(default=20, ge=1, le=100),
    ativo: Optional[bool] = Query(default=True),
    busca: Optional[str] = Query(default=None, description="Busca por nome ou CPF"),
):
    query = select(Morador).where(Morador.ativo == ativo)

    if usuario.tipo != "admin":
        query = query.where(Morador.condominio_id == usuario.condominio_id)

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
    if usuario.tipo not in ("admin", *TIPOS_GESTAO) and usuario.id != morador_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão")

    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    if not _mesmo_condominio(usuario, morador):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão")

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

    if not _mesmo_condominio(usuario, morador):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sem permissão")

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
    usuario: Morador = Depends(require_gestao),
):
    if usuario.tipo != "admin":
        _exigir_condominio(usuario)

    resultado = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = resultado.scalar_one_or_none()

    if not morador or not _mesmo_condominio(usuario, morador):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Morador não encontrado")

    morador.ativo = False
    await db.flush()
