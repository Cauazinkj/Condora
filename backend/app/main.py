"""
Ponto de entrada da aplicação FastAPI.

Aqui registramos todos os routers, middlewares e eventos de lifecycle.
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.db.database import engine, Base
from app.api.v1.endpoints import auth, moradores, visitantes

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Eventos de startup e shutdown da aplicação.
    
    IMPORTANTE: Em produção, use Alembic para migrations.
    O create_all abaixo é apenas para desenvolvimento inicial.
    """
    # Startup: cria tabelas se não existirem (dev only)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    yield  # Aplicação roda aqui

    # Shutdown: fecha o pool de conexões
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API do Sistema de Gestão Condominial - MVP",
    docs_url="/docs",        # Swagger UI automático
    redoc_url="/redoc",      # ReDoc (documentação alternativa)
    lifespan=lifespan,
)

# CORS - permite que o frontend (localhost:3000) acesse a API
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registra os routers com prefixo de versão
PREFIX = "/api/v1"
app.include_router(auth.router, prefix=PREFIX)
app.include_router(moradores.router, prefix=PREFIX)
app.include_router(visitantes.router, prefix=PREFIX)


@app.get("/health", tags=["Sistema"])
async def health_check():
    """Endpoint de healthcheck - usado pelo Docker e monitoramento."""
    return {"status": "ok", "version": settings.APP_VERSION}
