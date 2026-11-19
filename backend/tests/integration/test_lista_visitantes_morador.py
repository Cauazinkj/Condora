"""Morador só lista visitantes que cadastrou ou autorizou (spec `visitantes`)."""
from datetime import datetime, timedelta, timezone

import pytest

from app.models.models import Unidade
from tests.factories import criar_condominio
from tests.integration.conftest import fazer_login


def _qr(visitante_id, unidade_id) -> dict:
    agora = datetime.now(timezone.utc)
    return {
        "visitante_public_id": str(visitante_id),
        "unidade_destino_public_id": str(unidade_id),
        "valido_de": agora.isoformat(),
        "valido_ate": (agora + timedelta(hours=2)).isoformat(),
    }


@pytest.mark.asyncio
async def test_morador_ve_o_que_cadastrou_e_nao_o_do_vizinho(client, db, login_como):
    condominio = await criar_condominio(db)
    await login_como("morador", condominio=condominio)
    meu = (await client.post("/api/v1/visitantes", json={"nome": "Visita do A", "cpf": "52998224725"})).json()

    lista_de_quem_cadastrou = await client.get("/api/v1/visitantes")
    await login_como("morador", condominio=condominio)
    lista_do_vizinho = await client.get("/api/v1/visitantes")

    assert [v["public_id"] for v in lista_de_quem_cadastrou.json()] == [meu["public_id"]]
    assert lista_do_vizinho.json() == []


@pytest.mark.asyncio
async def test_morador_ve_visitante_que_autorizou_e_gestor_ve_o_condominio(client, db, login_como):
    condominio = await criar_condominio(db)
    morador = await login_como("morador", condominio=condominio)
    vizinho = await login_como("morador", condominio=condominio)
    gestor = await login_como("gestor", condominio=condominio)
    do_gestor = (
        await client.post("/api/v1/visitantes", json={"nome": "Visita da gestão", "cpf": "39053344705"})
    ).json()

    await fazer_login(client, morador.email)
    unidade = await db.get(Unidade, morador.unidade_id)
    qr = await client.post(
        f"/api/v1/visitantes/{do_gestor['public_id']}/qrcode",
        json=_qr(do_gestor["public_id"], unidade.public_id),
    )
    assert qr.status_code == 201, qr.text
    lista_do_morador = await client.get("/api/v1/visitantes")

    await fazer_login(client, vizinho.email)
    lista_do_vizinho = await client.get("/api/v1/visitantes")
    await fazer_login(client, gestor.email)
    lista_do_gestor = await client.get("/api/v1/visitantes")

    assert [v["public_id"] for v in lista_do_morador.json()] == [do_gestor["public_id"]]
    assert lista_do_vizinho.json() == []
    assert do_gestor["public_id"] in {v["public_id"] for v in lista_do_gestor.json()}
