"""Listagem de moradores mascara o CPF; o perfil por id não (D-15)."""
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
