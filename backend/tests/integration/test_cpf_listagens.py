"""Listagens e a validação do QR não devolvem o CPF gravado (D-15)."""
from datetime import datetime, timedelta, timezone

import pytest

from tests.factories import criar_condominio, criar_usuario

CPF = "39053344705"


@pytest.mark.asyncio
async def test_listagens_e_validacao_nao_devolvem_o_cpf_gravado(client, db, login_como):
    condominio = await criar_condominio(db)
    pessoa = await criar_usuario(db, "morador", condominio=condominio, cpf=CPF)
    await login_como("gestor", condominio=condominio)
    visitante = (await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": CPF})).json()
    agora = datetime.now(timezone.utc)
    qr = (
        await client.post(
            f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
            json={
                "visitante_public_id": visitante["public_id"],
                "valido_de": agora.isoformat(),
                "valido_ate": (agora + timedelta(hours=1)).isoformat(),
            },
        )
    ).json()

    moradores = await client.get("/api/v1/moradores")
    visitantes = await client.get("/api/v1/visitantes")
    await login_como("porteiro", condominio=condominio)
    validacao = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})

    assert moradores.status_code == visitantes.status_code == validacao.status_code == 200
    for resposta in (moradores, visitantes, validacao):
        assert CPF not in resposta.text
    assert any(item["public_id"] == str(pessoa.public_id) for item in moradores.json())
    assert any(item["public_id"] == visitante["public_id"] for item in visitantes.json())
