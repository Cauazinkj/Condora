"""Fumaça do ambiente de integração: banco certo, estado limpo a cada teste."""
import pytest
from sqlalchemy import func, select, text

from app.core import redis as redis_client
from app.db.database import AsyncSessionLocal
from app.models.models import Condominio


@pytest.mark.asyncio
async def test_usa_banco_de_teste():
    async with AsyncSessionLocal() as db:
        nome = (await db.execute(text("SELECT current_database()"))).scalar_one()
    assert nome.endswith("_test")


@pytest.mark.asyncio
@pytest.mark.parametrize("rodada", [1, 2])
async def test_cada_teste_comeca_com_banco_e_redis_vazios(rodada):
    async with AsyncSessionLocal() as db:
        assert (await db.execute(select(func.count()).select_from(Condominio))).scalar_one() == 0
        db.add(
            Condominio(
                nome=f"Condomínio {rodada}",
                cnpj=f"00.000.000/000{rodada}-00",
                endereco="Rua A, 1",
                cidade="São Paulo",
                estado="SP",
                cep="01000-000",
            )
        )
        await db.commit()

    r = await redis_client.get_redis()
    assert await r.dbsize() == 0
    await r.set("marcador", str(rodada))
