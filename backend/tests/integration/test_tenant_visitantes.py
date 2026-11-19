"""Geração de QR e listagem de visitantes não cruzam condomínio (specs `tenancy` e `visitantes`)."""
import uuid
from datetime import datetime, timedelta, timezone

import pytest

from app.models.models import Visitante
from tests.factories import criar_condominio, criar_unidade
from tests.integration.conftest import fazer_login

GESTAO = ["gestor", "sindico"]


def _qr(visitante_id, unidade_id) -> dict:
    agora = datetime.now(timezone.utc)
    return {
        "visitante_public_id": str(visitante_id),
        "unidade_destino_public_id": str(unidade_id),
        "valido_de": agora.isoformat(),
        "valido_ate": (agora + timedelta(hours=2)).isoformat(),
    }


async def _visitante(db, condominio_id, nome="Visita Alheia") -> Visitante:
    visitante = Visitante(nome=nome, cpf="52998224725", condominio_id=condominio_id)
    db.add(visitante)
    await db.commit()
    await db.refresh(visitante)
    return visitante


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_visitante_de_outro_condominio_tem_o_mesmo_corpo_de_id_inexistente(client, db, login_como, tipo):
    meu = await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=meu)
    alheio = await _visitante(db, (await criar_condominio(db)).id)
    await login_como(tipo, condominio=meu)

    outro = await client.post(f"/api/v1/visitantes/{alheio.public_id}/qrcode", json=_qr(alheio.public_id, unidade.public_id))
    ausente = await client.post(f"/api/v1/visitantes/{uuid.uuid4()}/qrcode", json=_qr(uuid.uuid4(), unidade.public_id))

    assert outro.status_code == 404
    assert outro.json() == ausente.json()
    assert "Visita Alheia" not in outro.text


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_unidade_de_outro_condominio_tem_o_mesmo_corpo_de_unidade_inexistente(client, db, login_como, tipo):
    meu = await criar_condominio(db)
    unidade_alheia = await criar_unidade(db, condominio=await criar_condominio(db))
    await login_como(tipo, condominio=meu)
    visitante = (await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})).json()

    alheia = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"], unidade_alheia.public_id)
    )
    inexistente = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode", json=_qr(visitante["public_id"], uuid.uuid4())
    )

    assert alheia.status_code == 404
    assert alheia.json() == inexistente.json()


@pytest.mark.asyncio
async def test_listagem_recusa_usuario_sem_condominio(client, db, login_como):
    porteiro = await login_como("porteiro")
    await _visitante(db, None, nome="Visitante sem condomínio")
    porteiro.condominio_id = None
    await db.commit()
    await fazer_login(client, porteiro.email)

    resposta = await client.get("/api/v1/visitantes")

    assert resposta.status_code == 403
    assert resposta.json()["detail"] == "Usuário sem condomínio vinculado"
    assert "Visitante sem condomínio" not in resposta.text
