"""
Testes do ciclo de vida (lifespan) da aplicação.

O schema é responsabilidade exclusiva do Alembic (D-30): o startup não pode
criar nem alterar tabelas. O engine e o Redis são trocados por dublês para
o teste rodar sem banco.
"""
import pytest

from app import main


class _EngineEspiao:
    def __init__(self):
        self.chamadas: list[str] = []

    def begin(self):
        self.chamadas.append("begin")
        raise AssertionError("o startup não deve abrir transação no banco")

    async def dispose(self):
        self.chamadas.append("dispose")


@pytest.fixture
def engine_espiao(monkeypatch):
    engine = _EngineEspiao()
    monkeypatch.setattr(main, "engine", engine)

    async def _noop():
        return None

    monkeypatch.setattr(main.redis_client, "get_redis", _noop)
    monkeypatch.setattr(main.redis_client, "close_redis", _noop)
    return engine


@pytest.mark.asyncio
async def test_startup_nao_cria_tabelas(engine_espiao):
    async with main.lifespan(main.app):
        pass

    assert "begin" not in engine_espiao.chamadas


@pytest.mark.asyncio
async def test_shutdown_libera_conexoes(engine_espiao):
    async with main.lifespan(main.app):
        pass

    assert engine_espiao.chamadas == ["dispose"]
