import uuid
from typing import Callable

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core import redis as redis_client
from app.core.roles import TIPOS_GESTAO
from app.core.security import decode_token
from app.db.database import get_db
from app.models.models import Morador


def _extract_token(request: Request) -> str | None:
    token = request.cookies.get("access_token")
    if token:
        return token
    auth = request.headers.get("Authorization")
    if auth and auth.lower().startswith("bearer "):
        return auth[7:].strip()
    return None


async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db),
) -> Morador:
    token = _extract_token(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado",
        )

    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido ou expirado",
        )

    jti = payload.get("jti")
    if jti and await redis_client.is_blacklisted(jti):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessão encerrada",
        )

    try:
        morador_id = uuid.UUID(str(payload.get("sub")))
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido",
        )

    result = await db.execute(select(Morador).where(Morador.id == morador_id))
    morador = result.scalar_one_or_none()

    if not morador or not morador.ativo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário inativo ou não encontrado",
        )

    if payload.get("tipo") and morador.tipo != payload.get("tipo"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessão inválida",
        )

    return morador


def require_roles(*tipos: str) -> Callable:
    async def checker(usuario: Morador = Depends(get_current_user)) -> Morador:
        if usuario.tipo not in tipos:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Sem permissão para este recurso",
            )
        return usuario

    return checker


require_admin = require_roles("admin")
require_gestao = require_roles(*TIPOS_GESTAO, "admin")
require_porteiro = require_roles("porteiro")
require_leitura_acessos = require_roles("porteiro", *TIPOS_GESTAO)
require_morador = require_roles("morador", "sindico")
require_autoriza_visita = require_roles("morador", *TIPOS_GESTAO, "admin")


def pertence_ao_tenant(usuario: Morador, condominio_id: uuid.UUID | None) -> bool:
    """Admin atravessa tenant. Para os demais, NULL não é igual a NULL."""
    if usuario.tipo == "admin":
        return True
    return usuario.condominio_id is not None and usuario.condominio_id == condominio_id


def get_in_tenant_or_404(usuario: Morador, recurso, condominio_id: uuid.UUID | None, detail: str):
    """404 idêntico para recurso ausente e recurso de outro condomínio."""
    if recurso is None or not pertence_ao_tenant(usuario, condominio_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)
    return recurso
