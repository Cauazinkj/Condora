"""CPF mascarado nas listagens e na validação do QR (D-15)."""
from datetime import datetime, timedelta, timezone

import pytest

from tests.factories import criar_condominio, criar_usuario


@pytest.mark.asyncio
async def test_listagem_mascara_cpf_e_o_perfil_nao(client, db, login_como):
    condominio = await criar_condominio(db)
    pessoa = await criar_usuario(db, "morador", condominio=condominio, cpf="52998224725")
    await login_como("gestor", condominio=condominio)

    lista = await client.get("/api/v1/moradores")
    perfil = await client.get(f"/api/v1/moradores/{pessoa.public_id}")

    cpf_na_lista = next(item["cpf"] for item in lista.json() if item["public_id"] == str(pessoa.public_id))
    assert cpf_na_lista == "***.***.***-25"
    assert "52998224725" not in lista.text
    assert perfil.json()["cpf"] == "52998224725"


@pytest.mark.asyncio
async def test_listagem_de_visitantes_mascara_cpf(client, login_como):
    await login_como("gestor")
    criado = (
        await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})
    ).json()

    lista = await client.get("/api/v1/visitantes")

    cpf_na_lista = next(item["cpf"] for item in lista.json() if item["public_id"] == criado["public_id"])
    assert criado["cpf"] == "52998224725"
    assert cpf_na_lista == "***.***.***-25"
    assert "52998224725" not in lista.text


@pytest.mark.asyncio
async def test_validacao_de_qr_mascara_cpf(client, db, login_como):
    condominio = await criar_condominio(db)
    await login_como("gestor", condominio=condominio)
    visitante = (
        await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})
    ).json()
    agora = datetime.now(timezone.utc)
    qr = (
        await client.post(
            f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
            json={
                "visitante_public_id": visitante["public_id"],
                "valido_de": agora.isoformat(),
                "valido_ate": (agora + timedelta(hours=2)).isoformat(),
            },
        )
    ).json()
    await login_como("porteiro", condominio=condominio)

    resposta = await client.post("/api/v1/visitantes/validar-qr", json={"codigo": qr["token_acesso"]})

    assert resposta.status_code == 200, resposta.text
    assert resposta.json()["visitante"]["cpf"] == "***.***.***-25"
    assert "52998224725" not in resposta.text
