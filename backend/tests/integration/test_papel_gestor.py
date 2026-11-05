"""Papel gestor: login, cadastro e troca de papel (specs `auth` e `tenancy`)."""
import pytest

from app.models.models import Condominio
from tests.factories import criar_condominio, criar_usuario
from tests.integration.conftest import fazer_login


def _cadastro(tipo: str, **campos) -> dict:
    return {
        "nome": "Novo Usuário",
        "cpf": "52998224725",
        "email": "novo@teste.com",
        "password": "Senha@123",
        "tipo": tipo,
        **campos,
    }


@pytest.mark.asyncio
async def test_login_como_gestor(client, db):
    gestor = await criar_usuario(db, "gestor")

    resposta = await fazer_login(client, gestor.email)

    assert resposta.status_code == 200
    assert resposta.json() == {"tipo": "gestor"}


@pytest.mark.asyncio
async def test_admin_cria_gestor_vinculado_ao_condominio(client, db, login_como):
    condominio = await criar_condominio(db)
    await login_como("admin")

    resposta = await client.post(
        "/api/v1/moradores", json=_cadastro("gestor", condominio_public_id=str(condominio.public_id))
    )

    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["tipo"] == "gestor"
    assert corpo["condominio_public_id"] == str(condominio.public_id)
    assert corpo["unidade_public_id"] is None


@pytest.mark.asyncio
async def test_gestor_sem_condominio_e_recusado(client, login_como):
    await login_como("admin")

    resposta = await client.post("/api/v1/moradores", json=_cadastro("gestor"))

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "Gestor precisa de condominio_id"


@pytest.mark.asyncio
async def test_cadastro_com_tipo_desconhecido_retorna_422(client, login_como):
    await login_como("admin")

    resposta = await client.post("/api/v1/moradores", json=_cadastro("zelador"))

    assert resposta.status_code == 422


@pytest.mark.asyncio
async def test_troca_de_papel_para_tipo_desconhecido_retorna_422(client, db, login_como):
    alvo = await criar_usuario(db, "morador")
    await login_como("admin")

    resposta = await client.patch(f"/api/v1/admin/moradores/{alvo.public_id}/tipo", json={"tipo": "zelador"})

    assert resposta.status_code == 422


@pytest.mark.asyncio
async def test_troca_de_papel_para_gestor_remove_unidade_e_mantem_condominio(client, db, login_como):
    alvo = await criar_usuario(db, "morador")
    await login_como("admin")

    resposta = await client.patch(f"/api/v1/admin/moradores/{alvo.public_id}/tipo", json={"tipo": "gestor"})

    assert resposta.status_code == 200, resposta.text
    corpo = resposta.json()
    assert corpo["tipo"] == "gestor"
    assert corpo["unidade_public_id"] is None
    assert corpo["condominio_public_id"] == str((await db.get(Condominio, alvo.condominio_id)).public_id)


@pytest.mark.asyncio
async def test_troca_de_papel_para_gestor_sem_condominio_retorna_400(client, db, login_como):
    alvo = await criar_usuario(db, "admin")
    await login_como("admin")

    resposta = await client.patch(f"/api/v1/admin/moradores/{alvo.public_id}/tipo", json={"tipo": "gestor"})

    assert resposta.status_code == 400
    assert resposta.json()["detail"] == "Gestor precisa de condominio_id"
