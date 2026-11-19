"""Unidade de destino é opcional e admin gera QR (spec `visitantes`, D-21)."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import select

from app.models.models import AcessoQR
from tests.factories import criar_condominio, criar_unidade


def _qr(visitante_id, unidade_id=None) -> dict:
    agora = datetime.now(timezone.utc)
    corpo = {
        "visitante_public_id": str(visitante_id),
        "valido_de": agora.isoformat(),
        "valido_ate": (agora + timedelta(hours=2)).isoformat(),
    }
    if unidade_id is not None:
        corpo["unidade_destino_public_id"] = str(unidade_id)
    return corpo


async def _visitante(client) -> dict:
    resposta = await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})
    assert resposta.status_code == 201, resposta.text
    return resposta.json()


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["gestor", "morador", "admin"])
async def test_qr_sem_unidade_grava_nulo(client, db, login_como, tipo):
    await login_como(tipo)
    visitante = await _visitante(client)

    resposta = await client.post(f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"]))

    assert resposta.status_code == 201, resposta.text
    acesso = (
        await db.execute(select(AcessoQR).where(AcessoQR.public_id == uuid.UUID(resposta.json()["public_id"])))
    ).scalar_one()
    assert acesso.unidade_destino_id is None


@pytest.mark.asyncio
async def test_unidade_de_outro_condominio_tem_o_mesmo_corpo_de_unidade_inexistente(client, db, login_como):
    meu = await criar_condominio(db)
    alheia = await criar_unidade(db, condominio=await criar_condominio(db))
    await login_como("sindico", condominio=meu)
    visitante = await _visitante(client)

    outro = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"], alheia.public_id)
    )
    ausente = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"], uuid.uuid4())
    )

    assert outro.status_code == 404
    assert outro.json() == ausente.json()


@pytest.mark.asyncio
async def test_porteiro_nao_gera_qr(client, login_como):
    await login_como("porteiro")
    visitante = await _visitante(client)

    resposta = await client.post(f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"]))

    assert resposta.status_code == 403
