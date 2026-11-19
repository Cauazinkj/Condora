"""CPF do visitante é obrigatório e tem 11 dígitos (spec `visitantes`, D-14)."""
import pytest

from tests.factories import criar_condominio


@pytest.mark.asyncio
@pytest.mark.parametrize("cpf", [None, "", "123", "123456789012"])
async def test_cpf_ausente_ou_invalido_retorna_422(client, db, login_como, cpf):
    await login_como("gestor")
    corpo = {"nome": "Visita"}
    if cpf is not None:
        corpo["cpf"] = cpf

    resposta = await client.post("/api/v1/visitantes", json=corpo)

    assert resposta.status_code == 422


@pytest.mark.asyncio
async def test_cpf_com_mascara_e_gravado_so_com_digitos(client, login_como):
    await login_como("porteiro")

    resposta = await client.post(
        "/api/v1/visitantes", json={"nome": "Visita", "cpf": "529.982.247-25"}
    )

    assert resposta.status_code == 201, resposta.text
    assert resposta.json()["cpf"] == "52998224725"
