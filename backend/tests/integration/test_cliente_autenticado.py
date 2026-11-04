"""O helper de login precisa funcionar para todos os papéis antes de testar permissões."""
import pytest


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["admin", "sindico", "porteiro", "morador"])
async def test_login_como_autentica_o_cliente(client, login_como, tipo):
    usuario = await login_como(tipo)

    resposta = await client.get("/api/v1/auth/me")

    assert resposta.status_code == 200, resposta.text
    corpo = resposta.json()
    assert corpo["email"] == usuario.email
    assert corpo["tipo"] == tipo


@pytest.mark.asyncio
async def test_cliente_sem_login_recebe_401(client):
    resposta = await client.get("/api/v1/auth/me")

    assert resposta.status_code == 401
