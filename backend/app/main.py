from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core import redis as redis_client
from app.core.config import get_settings
from app.core.log_seguro import instalar
from app.db.database import engine
from app.api.v1.endpoints import admin, auth, condominios, moradores, portaria, veiculos, visitantes

settings = get_settings()
instalar()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Schema só via Alembic (D-30): `alembic upgrade head` roda antes do servidor.
    await redis_client.get_redis()

    yield

    await redis_client.close_redis()
    await engine.dispose()


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API do Sistema de Gestão Condominial - MVP",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
    redirect_slashes=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PREFIX = "/api/v1"
app.include_router(auth.router, prefix=PREFIX)
app.include_router(admin.router, prefix=PREFIX)
app.include_router(condominios.router, prefix=PREFIX)
app.include_router(moradores.router, prefix=PREFIX)
app.include_router(portaria.router, prefix=PREFIX)
app.include_router(visitantes.router, prefix=PREFIX)
app.include_router(veiculos.router, prefix=PREFIX)


@app.get("/health", tags=["Sistema"])
async def health_check():
    """Endpoint de healthcheck - usado pelo Docker e monitoramento."""
    return {"status": "ok", "version": settings.APP_VERSION}
