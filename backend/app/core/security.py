"""
Módulo de segurança: geração/verificação de JWT e hash de senhas.

Por que separar aqui?
- Single Responsibility: cada módulo tem uma função clara
- Reutilização: qualquer endpoint pode importar sem duplicar código
- Testabilidade: funções puras são fáceis de testar unitariamente
"""
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import get_settings

settings = get_settings()

# CryptContext gerencia o algoritmo de hash de senhas
# bcrypt é o padrão da indústria para senhas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    """Gera hash seguro da senha. NUNCA armazene senha em texto puro."""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica se a senha digitada bate com o hash armazenado."""
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(subject: str | Any, expires_delta: timedelta | None = None) -> str:
    """
    Cria um JWT de acesso.
    
    O 'subject' geralmente é o ID do usuário.
    O token expira em ACCESS_TOKEN_EXPIRE_MINUTES (padrão: 60 min).
    """
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = {"sub": str(subject), "exp": expire, "type": "access"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(subject: str | Any) -> str:
    """
    Cria um JWT de refresh (vida longa).
    Usado para renovar o access token sem novo login.
    """
    expire = datetime.now(timezone.utc) + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = {"sub": str(subject), "exp": expire, "type": "refresh"}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict | None:
    """
    Decodifica e valida um JWT.
    Retorna None se inválido ou expirado.
    """
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
