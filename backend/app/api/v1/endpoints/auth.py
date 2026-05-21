"""
Endpoints de autenticação: login, logout, refresh e perfil.
Tokens em cookies HttpOnly — não retornados no body.
"""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.cookies import clear_auth_cookies, set_auth_cookies
from app.core.deps import get_current_user
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    verify_password,
)
from app.db.database import get_db
from app.models.models import Morador
from app.schemas.schemas import LoginRequest, LoginResponse, MoradorResponse

router = APIRouter(prefix="/auth", tags=["Autenticação"])


@router.post("/login", response_model=LoginResponse)
async def login(
    dados: LoginRequest,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Morador).where(Morador.email == dados.email, Morador.ativo == True)
    )
    morador = result.scalar_one_or_none()

    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciais inválidas",
    )

    if not morador or not verify_password(dados.password, morador.senha_hash):
        raise credenciais_invalidas

    access = create_access_token(str(morador.id), morador.tipo)
    refresh = create_refresh_token(str(morador.id), morador.tipo)
    set_auth_cookies(response, access, refresh, morador.tipo)

    return LoginResponse(tipo=morador.tipo)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response):
    clear_auth_cookies(response)


@router.post("/refresh", status_code=status.HTTP_204_NO_CONTENT)
async def refresh_token(
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    token = request.cookies.get("refresh_token")
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token ausente",
        )

    payload = decode_token(token)
    if not payload or payload.get("type") != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token inválido",
        )

    result = await db.execute(
        select(Morador).where(
            Morador.id == uuid.UUID(str(payload.get("sub"))),
            Morador.ativo == True,
        )
    )
    morador = result.scalar_one_or_none()
    if not morador:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário inativo",
        )

    access = create_access_token(str(morador.id), morador.tipo)
    refresh = create_refresh_token(str(morador.id), morador.tipo)
    set_auth_cookies(response, access, refresh, morador.tipo)


@router.get("/me", response_model=MoradorResponse)
async def me(usuario: Morador = Depends(get_current_user)):
    return usuario
