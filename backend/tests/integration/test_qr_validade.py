"""Janela de 24h, uso único e QR expirado (spec `visitantes`, D-12 e D-13)."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from sqlalchemy import select

from app.models.models import AcessoQR
from tests.factories import criar_condominio


def _corpo(visitante_id, de: datetime, ate: datetime) -> dict:
    return {
        "visitante_public_id": str(visitante_id),
        "valido_de": de.isoformat(),
        "valido_ate": ate.isoformat(),
    }


@pytest.mark.asyncio
async def test_janela_acima_de_24h_retorna_422_e_24h_exatas_cria(client, login_como):
    await login_como("morador")
    visitante = (
        await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})
    ).json()
    de = datetime.now(timezone.utc)

    acima = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
        json=_corpo(visitante["public_id"], de, de + timedelta(hours=24, minutes=1)),
    )
    exatas = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
        json=_corpo(visitante["public_id"], de, de + timedelta(hours=24)),
    )

    assert acima.status_code == 422
    assert acima.json()["detail"] == "Validade do QR não pode passar de 24 horas"
    assert exatas.status_code == 201, exatas.text


@pytest.mark.asyncio
async def test_segunda_validacao_nao_libera_de_novo(client, db, login_como):
    condominio = await criar_condominio(db)
    await login_como("gestor", condominio=condominio)
    visitante = (
        await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})
    ).json()
    agora = datetime.now(timezone.utc)
    qr = (
        await client.post(
            f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
            json=_corpo(visitante["public_id"], agora, agora + timedelta(hours=2)),
        )
    ).json()
    await login_como("porteiro", condominio=condominio)

    primeira = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})
    segunda = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})

    assert primeira.json()["valido"] is True
    assert segunda.json()["valido"] is False
    assert segunda.json()["motivo"] == "QR Code já foi utilizado"


@pytest.mark.asyncio
async def test_qr_expirado_nao_e_marcado_como_usado(client, db, login_como):
    condominio = await criar_condominio(db)
    await login_como("gestor", condominio=condominio)
    visitante = (
        await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})
    ).json()
    agora = datetime.now(timezone.utc)
    qr = (
        await client.post(
            f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
            json=_corpo(visitante["public_id"], agora - timedelta(hours=2), agora - timedelta(hours=1)),
        )
    ).json()
    await login_como("porteiro", condominio=condominio)

    resposta = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})

    acesso = (
        await db.execute(select(AcessoQR).where(AcessoQR.public_id == uuid.UUID(qr["public_id"])))
    ).scalar_one()
    assert resposta.json()["valido"] is False
    assert resposta.json()["motivo"] == "QR Code expirado"
    assert acesso.usado is False
