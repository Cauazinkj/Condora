"""Fluxo feliz da portaria: criar visitante, gerar QR e validar (SCOPE §7)."""
import time
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models.models import LogAcesso
from tests.factories import criar_condominio

CPF = "52998224725"


@pytest.mark.asyncio
async def test_porteiro_valida_qr_recem_gerado_em_menos_de_5s(client, db, login_como):
    condominio = await criar_condominio(db)
    await login_como("morador", condominio=condominio)
    criado = await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": CPF})
    assert criado.status_code == 201, criado.text
    visitante = criado.json()

    agora = datetime.now(timezone.utc)
    qr = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
        json={
            "visitante_public_id": visitante["public_id"],
            "valido_de": agora.isoformat(),
            "valido_ate": (agora + timedelta(hours=2)).isoformat(),
        },
    )
    assert qr.status_code == 201, qr.text

    await login_como("porteiro", condominio=condominio)
    inicio = time.perf_counter()
    validado = await client.post(
        "/api/v1/visitantes/validar-qr",
        json={"codigo": qr.json()["token_acesso"]},
    )
    duracao = time.perf_counter() - inicio

    assert validado.status_code == 200, validado.text
    assert duracao < 5
    corpo = validado.json()
    assert corpo["valido"] is True
    assert corpo["visitante"]["nome"] == "Visita"
    assert corpo["visitante"]["cpf"] == "***.***.***-25"
    assert CPF not in validado.text

    logs = (
        await db.execute(select(LogAcesso).where(LogAcesso.condominio_id == condominio.id))
    ).scalars().all()
    assert len(logs) == 1
    assert logs[0].status == "permitido"
