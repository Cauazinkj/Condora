"""Acessos recentes e resumo da portaria por papel (spec `portaria`)."""
from datetime import datetime, timedelta, timezone

import pytest

from tests.factories import criar_condominio, criar_log_acesso


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["porteiro", "gestor", "sindico"])
async def test_acessos_recentes_do_proprio_condominio_em_ordem_decrescente(client, db, login_como, tipo):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    agora = datetime.now(timezone.utc)
    antigo = await criar_log_acesso(db, condominio, data_hora=agora - timedelta(hours=3))
    recente = await criar_log_acesso(db, condominio, data_hora=agora - timedelta(hours=1), status="negado")
    meio = await criar_log_acesso(db, condominio, data_hora=agora - timedelta(hours=2))
    await criar_log_acesso(db, outro, data_hora=agora)
    await login_como(tipo, condominio=condominio)

    resposta = await client.get("/api/v1/portaria/acessos-recentes")

    assert resposta.status_code == 200
    assert [log["public_id"] for log in resposta.json()] == [str(recente.public_id), str(meio.public_id), str(antigo.public_id)]


@pytest.mark.asyncio
async def test_usuario_sem_condominio_nao_ve_logs_sem_condominio(client, db, login_como):
    condominio = await criar_condominio(db)
    legado = await criar_log_acesso(db, condominio)
    legado.condominio_id = None
    gestor = await login_como("gestor", condominio=condominio)
    gestor.condominio_id = None
    await db.commit()

    resposta = await client.get("/api/v1/portaria/acessos-recentes")

    assert resposta.status_code == 403


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["morador", "admin"])
async def test_morador_e_admin_nao_leem_acessos(client, login_como, tipo):
    await login_como(tipo)

    resposta = await client.get("/api/v1/portaria/acessos-recentes")

    assert resposta.status_code == 403


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo, esperado", [("porteiro", 200), ("gestor", 403), ("sindico", 403), ("morador", 403)])
async def test_resumo_continua_exclusivo_do_porteiro(client, login_como, tipo, esperado):
    await login_como(tipo)

    resposta = await client.get("/api/v1/portaria/resumo")

    assert resposta.status_code == esperado


@pytest.mark.asyncio
async def test_resumo_recusa_porteiro_sem_condominio_mesmo_com_log_nulo(client, db, login_como):
    condominio = await criar_condominio(db)
    legado = await criar_log_acesso(db, condominio, status="permitido")
    legado.condominio_id = None
    porteiro = await login_como("porteiro", condominio=condominio)
    porteiro.condominio_id = None
    await db.commit()

    resposta = await client.get("/api/v1/portaria/resumo")

    assert resposta.status_code == 403
    assert resposta.json()["detail"] == "Usuário sem condomínio vinculado"


@pytest.mark.asyncio
async def test_resumo_conta_apenas_logs_do_condominio(client, db, login_como):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    await criar_log_acesso(db, condominio, status="permitido")
    await criar_log_acesso(db, condominio, status="negado")
    await criar_log_acesso(db, outro, status="permitido")
    legado = await criar_log_acesso(db, condominio, status="permitido")
    legado.condominio_id = None
    await db.commit()
    await login_como("porteiro", condominio=condominio)

    resposta = await client.get("/api/v1/portaria/resumo")

    assert resposta.status_code == 200
    assert resposta.json() == {"permitidos_hoje": 1, "negados_hoje": 1}
