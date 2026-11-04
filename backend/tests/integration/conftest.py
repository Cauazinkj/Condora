"""
Fixtures dos testes de integração (API + PostgreSQL + Redis reais).

Pré-requisito: `docker compose up -d db redis`.
O banco usado é sempre o `<POSTGRES_DB>_test` definido no conftest raiz.
"""
import asyncio
from pathlib import Path

import asyncpg
import pytest
import pytest_asyncio
from alembic import command
from alembic.config import Config
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text
from sqlalchemy.engine import make_url

from app.core import redis as redis_client
from app.core.config import get_settings
from app.db.database import AsyncSessionLocal, Base, engine
from app.main import app
from app.models import models  # noqa: F401  (registra as tabelas no metadata)
from tests.factories import SENHA_PADRAO, criar_usuario

BACKEND_DIR = Path(__file__).resolve().parents[2]
TABELAS = ", ".join(tabela.name for tabela in reversed(Base.metadata.sorted_tables))


async def _criar_banco_se_nao_existe(url: str) -> None:
    alvo = make_url(url)
    conn = await asyncpg.connect(
        user=alvo.username,
        password=alvo.password,
        host=alvo.host,
        port=alvo.port or 5432,
        database="postgres",
    )
    try:
        existe = await conn.fetchval("SELECT 1 FROM pg_database WHERE datname = $1", alvo.database)
        if not existe:
            await conn.execute(f'CREATE DATABASE "{alvo.database}"')
    finally:
        await conn.close()


@pytest.fixture(scope="session")
def banco_de_teste() -> str:
    settings = get_settings()
    nome = make_url(settings.DATABASE_URL).database
    assert nome and nome.endswith("_test"), f"recusando rodar testes no banco '{nome}'"
    assert settings.REDIS_URL.endswith("/15"), f"recusando rodar testes no Redis '{settings.REDIS_URL}'"

    try:
        asyncio.run(_criar_banco_se_nao_existe(settings.DATABASE_URL))
    except OSError as exc:
        pytest.exit(f"Banco de teste inacessível ({exc}). Rode: docker compose up -d db redis", returncode=1)

    config = Config(str(BACKEND_DIR / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND_DIR / "alembic"))
    command.upgrade(config, "head")
    return nome


@pytest_asyncio.fixture(autouse=True)
async def estado_limpo(banco_de_teste):
    async with engine.begin() as conn:
        await conn.execute(text(f"TRUNCATE {TABELAS} RESTART IDENTITY CASCADE"))
    await (await redis_client.get_redis()).flushdb()

    yield

    # Cada teste roda num event loop novo; conexões abertas aqui não servem no próximo.
    await redis_client.close_redis()
    await engine.dispose()


@pytest_asyncio.fixture
async def db():
    async with AsyncSessionLocal() as sessao:
        yield sessao


@pytest_asyncio.fixture
async def client():
    """Cliente da API em memória; guarda os cookies HttpOnly como um navegador."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver") as cliente:
        yield cliente


async def fazer_login(cliente: AsyncClient, email: str, senha: str = SENHA_PADRAO):
    return await cliente.post("/api/v1/auth/login", json={"email": email, "password": senha})


@pytest_asyncio.fixture
async def login_como(client, db):
    """`await login_como("porteiro", condominio=c)` cria o usuário e loga o `client` com ele."""

    async def _login(tipo: str, **campos):
        usuario = await criar_usuario(db, tipo, **campos)
        resposta = await fazer_login(client, usuario.email)
        assert resposta.status_code == 200, resposta.text
        return usuario

    return _login
