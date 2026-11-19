"""GET e PATCH de morador por id não revelam recurso de outro condomínio (spec `tenancy`, D-11)."""
import uuid

import pytest

from tests.factories import criar_condominio, criar_usuario

GESTAO = ["gestor", "sindico"]


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
@pytest.mark.parametrize("metodo", ["get", "patch"])
async def test_outro_condominio_tem_o_mesmo_corpo_de_id_inexistente(client, db, login_como, tipo, metodo):
    condominio = await criar_condominio(db)
    alheio = await criar_usuario(db, "morador")
    await login_como(tipo, condominio=condominio)
    kwargs = {"json": {"telefone": "11988887777"}} if metodo == "patch" else {}

    outro = await getattr(client, metodo)(f"/api/v1/moradores/{alheio.public_id}", **kwargs)
    ausente = await getattr(client, metodo)(f"/api/v1/moradores/{uuid.uuid4()}", **kwargs)

    assert outro.status_code == 404
    assert outro.json() == ausente.json()


@pytest.mark.asyncio
async def test_pk_interna_tem_o_mesmo_corpo_de_id_inexistente(client, login_como):
    eu = await login_como("gestor")

    interno = await client.get(f"/api/v1/moradores/{eu.id}")
    ausente = await client.get(f"/api/v1/moradores/{uuid.uuid4()}")

    assert interno.status_code == 404
    assert interno.json() == ausente.json()


@pytest.mark.asyncio
async def test_porteiro_recebe_403_no_proprio_condominio_e_404_fora(client, db, login_como):
    condominio = await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    alheio = await criar_usuario(db, "morador")
    porteiro = await login_como("porteiro", condominio=condominio)

    proprio = await client.get(f"/api/v1/moradores/{porteiro.public_id}")
    vizinho_resposta = await client.get(f"/api/v1/moradores/{vizinho.public_id}")
    alheio_resposta = await client.get(f"/api/v1/moradores/{alheio.public_id}")

    assert proprio.status_code == 200
    assert vizinho_resposta.status_code == 403
    assert alheio_resposta.status_code == 404


@pytest.mark.asyncio
async def test_admin_le_morador_de_qualquer_condominio(client, db, login_como):
    primeiro = await criar_usuario(db, "morador")
    segundo = await criar_usuario(db, "morador")
    await login_como("admin")

    respostas = [
        await client.get(f"/api/v1/moradores/{primeiro.public_id}"),
        await client.get(f"/api/v1/moradores/{segundo.public_id}"),
    ]

    assert [r.status_code for r in respostas] == [200, 200]


@pytest.mark.asyncio
async def test_usuario_sem_condominio_le_a_si_e_nao_ve_registro_nulo(client, db, login_como):
    condominio = await criar_condominio(db)
    eu = await login_como("gestor", condominio=condominio)
    outro_nulo = await criar_usuario(db, "porteiro", condominio=condominio)
    eu.condominio_id = None
    outro_nulo.condominio_id = None
    await db.commit()

    proprio = await client.get(f"/api/v1/moradores/{eu.public_id}")
    alheio = await client.get(f"/api/v1/moradores/{outro_nulo.public_id}")
    lista = await client.get("/api/v1/moradores")

    assert proprio.status_code == 200
    assert alheio.status_code == 404
    assert lista.status_code == 403
    assert lista.json()["detail"] == "Usuário sem condomínio vinculado"
