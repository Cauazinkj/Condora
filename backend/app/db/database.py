"""
Configuração da conexão com o banco de dados.

Por que async?
- FastAPI é assíncrono por natureza
- Queries async não bloqueiam o servidor enquanto esperam o banco
- Permite atender muito mais requisições simultâneas

Conceito importante - Session vs Engine:
- Engine: a "fábrica" de conexões (1 por aplicação)
- Session: uma transação com o banco (1 por request)
"""
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import get_settings

settings = get_settings()

# Engine assíncrono - pool de conexões gerenciado automaticamente
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,       # Loga queries SQL no modo dev (útil para debugar)
    pool_size=10,              # Máximo de conexões simultâneas no pool
    max_overflow=20,           # Conexões extras além do pool em picos
    pool_pre_ping=True,        # Testa a conexão antes de usar (evita conexões mortas)
)

# Factory de sessões - cada request recebe sua própria sessão
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,    # Evita queries extras após commit
)


class Base(DeclarativeBase):
    """
    Classe base para todos os modelos SQLAlchemy.
    Todos os models herdam dela para serem detectados pelo Alembic.
    """
    pass


async def get_db() -> AsyncSession:
    """
    Dependency Injection do FastAPI.
    
    Uso nos endpoints:
        async def meu_endpoint(db: AsyncSession = Depends(get_db)):
    
    O 'yield' garante que a sessão seja fechada após o request,
    mesmo se ocorrer uma exceção (equivalente ao try/finally).
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
