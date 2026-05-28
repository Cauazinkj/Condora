"""
Endpoints de autenticação: login, logout, refresh e perfil.
Tokens em cookies HttpOnly — não retornados no body.
"""
import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import redis as redis_client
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


def _condominio_str(morador: Morador) -> str | None:
    return str(morador.condominio_id) if morador.condominio_id else None


@router.post("/login", response_model=LoginResponse)
async def login(
    dados: LoginRequest,
    request: Request,
    response: Response,
    db: AsyncSession = Depends(get_db),
):
    ip = request.client.host if request.client else "unknown"

    if not await redis_client.is_login_allowed(ip):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Muitas tentativas de login. Aguarde 15 minutos.",
        )

    result = await db.execute(
        select(Morador).where(Morador.email == dados.email, Morador.ativo == True)
    )
    morador = result.scalar_one_or_none()

    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciais inválidas",
    )

    if not morador or not verify_password(dados.password, morador.senha_hash):
        await redis_client.record_failed_login(ip)
        raise credenciais_invalidas

    await redis_client.reset_failed_logins(ip)

    condo_id = _condominio_str(morador)
    access = create_access_token(str(morador.id), morador.tipo, condo_id)
    refresh = create_refresh_token(str(morador.id), morador.tipo, condo_id)
    set_auth_cookies(response, access, refresh, morador.tipo)

    return LoginResponse(tipo=morador.tipo)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(request: Request, response: Response):
    now = int(time.time())
    for cookie_key in ("access_token", "refresh_token"):
        token = request.cookies.get(cookie_key)
        if token:
            payload = decode_token(token)
            if payload:
                jti = payload.get("jti")
                exp = payload.get("exp", 0)
                ttl = int(exp) - now
                if jti and ttl > 0:
                    await redis_client.add_to_blacklist(jti, ttl)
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

    jti = payload.get("jti")
    if jti and await redis_client.is_blacklisted(jti):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessão encerrada",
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

    condo_id = _condominio_str(morador)
    access = create_access_token(str(morador.id), morador.tipo, condo_id)
    new_refresh = create_refresh_token(str(morador.id), morador.tipo, condo_id)
    set_auth_cookies(response, access, new_refresh, morador.tipo)


@router.get("/me", response_model=MoradorResponse)
async def me(usuario: Morador = Depends(get_current_user)):
    return usuario
