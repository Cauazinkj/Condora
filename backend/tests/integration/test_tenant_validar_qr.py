"""Validar QR de outro condomínio não revela dados nem consome o token (spec `visitantes`)."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models.models import AcessoQR, LogAcesso
from tests.factories import criar_condominio, criar_unidade
from tests.integration.conftest import fazer_login


def _qr(visitante_id, unidade_id) -> dict:
    agora = datetime.now(timezone.utc)
    return {
        "visitante_public_id": str(visitante_id),
        "unidade_destino_public_id": str(unidade_id),
        "valido_de": agora.isoformat(),
        "valido_ate": (agora + timedelta(hours=2)).isoformat(),
    }


async def _emitir_qr(client, db, login_como):
    meu = await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=meu)
    await login_como("gestor", condominio=meu)
    visitante = (await client.post("/api/v1/visitantes", json={"nome": "Visita do A", "cpf": "52998224725"})).json()
    qr = (
        await client.post(f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"], unidade.public_id))
    ).json()
    return meu, qr


@pytest.mark.asyncio
async def test_token_de_outro_condominio_equivale_a_token_desconhecido(client, db, login_como):
    meu, qr = await _emitir_qr(client, db, login_como)
    outro = await criar_condominio(db)
    await login_como("porteiro", condominio=outro)

    alheio = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})
    desconhecido = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": str(uuid.uuid4())})

    assert alheio.status_code == 200
    assert alheio.json() == desconhecido.json()
    assert alheio.json()["valido"] is False
    assert "Visita do A" not in alheio.text

    acesso = (
        await db.execute(select(AcessoQR).where(AcessoQR.public_id == uuid.UUID(qr["public_id"])))
    ).scalar_one()
    logs = (
        await db.execute(select(LogAcesso).where(LogAcesso.condominio_id == outro.id))
    ).scalars().all()

    assert acesso.usado is False
    assert [log.visitante_id for log in logs] == [None, None]
    assert {log.observacao for log in logs} == {"QR Code não encontrado"}

    await login_como("porteiro", condominio=meu)
    dono = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})
    assert dono.status_code == 200
    assert dono.json()["valido"] is True
    assert dono.json()["visitante"]["nome"] == "Visita do A"


@pytest.mark.asyncio
async def test_porteiro_sem_condominio_nao_valida_nem_consome(client, db, login_como):
    _, qr = await _emitir_qr(client, db, login_como)
    porteiro = await login_como("porteiro")
    porteiro.condominio_id = None
    await db.commit()
    await fazer_login(client, porteiro.email)

    resposta = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})

    acesso = (
        await db.execute(select(AcessoQR).where(AcessoQR.public_id == uuid.UUID(qr["public_id"])))
    ).scalar_one()
    assert resposta.status_code == 403
    assert resposta.json()["detail"] == "Usuário sem condomínio vinculado"
    assert acesso.usado is False
