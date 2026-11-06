"""Lista e cria veículo no tenant do morador dono."""
import uuid

import pytest

from tests.factories import criar_condominio, criar_usuario
from tests.integration.conftest import fazer_login


def _corpo(dono, placa, tag=""):
    return {
        "morador_public_id": str(dono.public_id),
        "placa": placa,
        "modelo": "Gol",
        "cor": "Prata",
        "tag_rfid": tag,
    }


@pytest.mark.asyncio
async def test_gestor_cria_no_proprio_condominio_sem_pk_interna(client, db, login_como):
    condominio = await criar_condominio(db)
    dono = await criar_usuario(db, "morador", condominio=condominio)
    await login_como("gestor", condominio=condominio)

    resposta = await client.post("/api/v1/veiculos", json=_corpo(dono, "abc1d23", " tag-1 "))

    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["placa"] == "ABC1D23"
    assert corpo["tag_rfid"] == "tag-1"
    assert corpo["morador_public_id"] == str(dono.public_id)
    assert corpo["morador_nome"] == dono.nome
    assert corpo["unidade_resumo"]
    assert "id" not in corpo
    assert "morador_id" not in corpo


@pytest.mark.asyncio
async def test_outro_condominio_tem_o_mesmo_404_de_dono_inexistente(client, db, login_como):
    meu = await criar_condominio(db)
    alheio = await criar_usuario(db, "morador")
    await login_como("gestor", condominio=meu)
    base = {"modelo": "Uno", "cor": "Branco", "placa": "XYZ9A87"}

    outro = await client.post("/api/v1/veiculos", json={**base, "morador_public_id": str(alheio.public_id)})
    ausente = await client.post("/api/v1/veiculos", json={**base, "morador_public_id": str(uuid.uuid4())})

    assert outro.status_code == 404
    assert outro.json() == ausente.json()


@pytest.mark.asyncio
async def test_placa_duplicada_409_e_tag_vazia_pode_repetir(client, db, login_como):
    condominio = await criar_condominio(db)
    dono = await criar_usuario(db, "morador", condominio=condominio)
    await login_como("gestor", condominio=condominio)

    primeira = await client.post("/api/v1/veiculos", json=_corpo(dono, "ABC1234", "  "))
    segunda = await client.post("/api/v1/veiculos", json=_corpo(dono, "DEF5678"))
    duplicada = await client.post("/api/v1/veiculos", json=_corpo(dono, "abc1234"))

    assert primeira.status_code == 201, primeira.text
    assert segunda.status_code == 201, segunda.text
    assert primeira.json()["tag_rfid"] is None
    assert segunda.json()["tag_rfid"] is None
    assert duplicada.status_code == 409


@pytest.mark.asyncio
async def test_morador_lista_so_o_proprio_e_gestor_nao_ve_outro_condominio(client, db, login_como):
    condominio = await criar_condominio(db)
    outro = await criar_condominio(db)
    eu = await criar_usuario(db, "morador", condominio=condominio)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    de_fora = await criar_usuario(db, "morador", condominio=outro)

    await login_como("gestor", condominio=outro)
    assert (await client.post("/api/v1/veiculos", json=_corpo(de_fora, "FORA123"))).status_code == 201

    gestor = await criar_usuario(db, "gestor", condominio=condominio)
    await fazer_login(client, gestor.email)
    assert (await client.post("/api/v1/veiculos", json=_corpo(eu, "MEU1234"))).status_code == 201
    assert (await client.post("/api/v1/veiculos", json=_corpo(vizinho, "VIZ1234"))).status_code == 201
    lista_gestor = await client.get("/api/v1/veiculos")

    await fazer_login(client, eu.email)
    lista_morador = await client.get("/api/v1/veiculos")

    assert lista_gestor.status_code == 200
    assert {item["placa"] for item in lista_gestor.json()} == {"MEU1234", "VIZ1234"}
    assert [item["morador_public_id"] for item in lista_morador.json()] == [str(eu.public_id)]
