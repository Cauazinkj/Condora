"""
Endpoints de autenticação: login e refresh token.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.database import get_db
from app.models.models import Morador
from app.schemas.schemas import LoginRequest, TokenResponse
from app.core.security import verify_password, create_access_token, create_refresh_token, decode_token

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
async def login(dados: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Autentica o morador e retorna tokens JWT.
    
    O erro retornado é SEMPRE o mesmo ("credenciais inválidas"),
    nunca "usuário não encontrado" ou "senha errada" separados.
    Isso evita ataques de enumeração de usuários.
    """
    # Busca o morador pelo email
    result = await db.execute(
        select(Morador).where(Morador.email == dados.email, Morador.ativo == True)
    )
    morador = result.scalar_one_or_none()

    # Erro genérico intencional - não revela se o email existe
    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciais inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )

    if not morador:
        raise credenciais_invalidas

    if not verify_password(dados.password, morador.senha_hash):
        raise credenciais_invalidas

    return TokenResponse(
        access_token=create_access_token(str(morador.id)),
        refresh_token=create_refresh_token(str(morador.id)),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(refresh_token: str, db: AsyncSession = Depends(get_db)):
    """Renova o access token usando o refresh token."""
    payload = decode_token(refresh_token)

    if not payload or payload.get("type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token inválido")

    morador_id = payload.get("sub")
    result = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = result.scalar_one_or_none()

    if not morador or not morador.ativo:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuário inativo")

    return TokenResponse(
        access_token=create_access_token(str(morador.id)),
        refresh_token=create_refresh_token(str(morador.id)),
    )
