"""
Gestor e síndico têm o mesmo resultado de autorização (spec `auth`, D-03).

Cada teste roda para os dois papéis; porteiro e morador são o controle negativo.
"""
from datetime import datetime, timedelta, timezone

import pytest

from tests.factories import criar_condominio, criar_unidade, criar_usuario

GESTAO = ["gestor", "sindico"]
SEM_GESTAO = ["porteiro", "morador"]


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_lista_apenas_usuarios_do_proprio_condominio(client, db, login_como, tipo):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    estranho = await criar_usuario(db, "morador", condominio=outro)
    eu = await login_como(tipo, condominio=condominio)

    resposta = await client.get("/api/v1/moradores")

    assert resposta.status_code == 200
    ids = {u["public_id"] for u in resposta.json()}
    assert ids == {str(vizinho.public_id), str(eu.public_id)}
    assert str(estranho.id) not in ids


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_busca_por_nome_fica_no_proprio_condominio(client, db, login_como, tipo):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    joao = await criar_usuario(db, "morador", condominio=condominio, nome="João Silva")
    await criar_usuario(db, "morador", condominio=condominio, nome="Maria Souza")
    await criar_usuario(db, "morador", condominio=outro, nome="João Pereira")
    await login_como(tipo, condominio=condominio)

    resposta = await client.get("/api/v1/moradores", params={"page": 1, "per_page": 20, "busca": "João"})

    assert resposta.status_code == 200
    assert [u["public_id"] for u in resposta.json()] == [str(joao.public_id)]


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_lista_unidades_so_do_proprio_condominio(client, db, login_como, tipo):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=condominio)
    await criar_unidade(db, condominio=outro)
    await login_como(tipo, condominio=condominio)

    resposta = await client.get("/api/v1/unidades", params={"condominio_public_id": str(outro.public_id)})

    assert resposta.status_code == 200
    unidades = resposta.json()
    assert {u["condominio_public_id"] for u in unidades} == {str(condominio.public_id)}
    assert str(unidade.public_id) in {u["public_id"] for u in unidades}


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_le_perfil_de_usuario_do_condominio(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    await login_como(tipo, condominio=condominio)

    resposta = await client.get(f"/api/v1/moradores/{vizinho.public_id}")

    assert resposta.status_code == 200
    assert resposta.json()["public_id"] == str(vizinho.public_id)


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_gera_qr_para_unidade_do_condominio(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=condominio)
    await login_como(tipo, condominio=condominio)
    visitante = (await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})).json()
    agora = datetime.now(timezone.utc)

    resposta = await client.post(
        f"/api/v1/visitantes/{visitante['public_id']}/qrcode",
        json={
            "visitante_public_id": visitante["public_id"],
            "unidade_destino_public_id": str(unidade.public_id),
            "valido_de": agora.isoformat(),
            "valido_ate": (agora + timedelta(hours=2)).isoformat(),
        },
    )

    assert resposta.status_code == 201, resposta.text
    assert resposta.json()["token_acesso"]


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", SEM_GESTAO)
@pytest.mark.parametrize("rota", ["/api/v1/moradores", "/api/v1/unidades"])
async def test_papeis_sem_gestao_recebem_403(client, login_como, tipo, rota):
    await login_como(tipo)

    resposta = await client.get(rota)

    assert resposta.status_code == 403
