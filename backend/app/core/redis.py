"""
Cliente Redis compartilhado para estado distribuído.

Por que isso importa para escala horizontal:
- Qualquer instância do backend consegue verificar se um token foi revogado
- Rate limiting de login é global (não por instância)
- Estado nunca fica preso em memória de uma só instância
"""
from typing import Optional

import redis.asyncio as aioredis

from app.core.config import get_settings

settings = get_settings()

_redis: Optional[aioredis.Redis] = None

_LOGIN_MAX_ATTEMPTS = 10
_LOGIN_WINDOW_SECONDS = 90


async def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = await aioredis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return _redis


async def close_redis() -> None:
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None


# ─── Token Blacklist ──────────────────────────────────────────────────────────

async def add_to_blacklist(jti: str, ttl_seconds: int) -> None:
    if ttl_seconds <= 0:
        return
    r = await get_redis()
    await r.setex(f"blacklist:{jti}", ttl_seconds, "1")


async def is_blacklisted(jti: str) -> bool:
    r = await get_redis()
    return bool(await r.exists(f"blacklist:{jti}"))


# ─── Rate Limiting de Login ───────────────────────────────────────────────────

async def is_login_allowed(key: str) -> bool:
    r = await get_redis()
    count = await r.get(f"ratelimit:{key}")
    return count is None or int(count) < _LOGIN_MAX_ATTEMPTS


async def record_failed_login(key: str) -> None:
    r = await get_redis()
    rate_key = f"ratelimit:{key}"
    count = await r.incr(rate_key)
    if count == 1:
        await r.expire(rate_key, _LOGIN_WINDOW_SECONDS)


async def reset_failed_logins(key: str) -> None:
    r = await get_redis()
    await r.delete(f"ratelimit:{key}")
