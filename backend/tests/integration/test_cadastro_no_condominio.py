"""Gestor e síndico criam e desativam usuários do próprio condomínio (specs `moradores` e `tenancy`)."""
import uuid

import pytest

from app.models.models import Morador
from tests.factories import criar_condominio, criar_unidade, criar_usuario

GESTAO = ["gestor", "sindico"]


def _cadastro(tipo: str, **campos) -> dict:
    return {
        "nome": "Novo Usuário",
        "cpf": "52998224725",
        "email": "novo@teste.com",
        "password": "Senha@123",
        "tipo": tipo,
        **campos,
    }


async def _recarregar(db, usuario_id) -> Morador:
    db.expire_all()
    return await db.get(Morador, uuid.UUID(str(usuario_id)))


# ─── Criação ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_cria_morador_com_unidade_do_condominio(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=condominio)
    await login_como(tipo, condominio=condominio)

    resposta = await client.post("/api/v1/moradores", json=_cadastro("morador", unidade_id=str(unidade.id)))

    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["condominio_id"] == str(condominio.id)
    assert corpo["unidade_id"] == str(unidade.id)
    criado = await _recarregar(db, corpo["id"])
    assert criado.senha_hash.startswith("$2") and "Senha@123" not in criado.senha_hash


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
@pytest.mark.parametrize("novo_tipo", ["porteiro", "gestor"])
@pytest.mark.parametrize("condominio_no_corpo", ["omitido", "outro"])
async def test_usuario_criado_fica_no_condominio_de_quem_cria(
    client, db, login_como, tipo, novo_tipo, condominio_no_corpo
):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    await login_como(tipo, condominio=condominio)
    extra = {"condominio_id": str(outro.id)} if condominio_no_corpo == "outro" else {}

    resposta = await client.post("/api/v1/moradores", json=_cadastro(novo_tipo, **extra))

    assert resposta.status_code == 201, resposta.text
    assert resposta.json()["condominio_id"] == str(condominio.id)


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_gestao_nao_cria_admin(client, login_como, tipo):
    await login_como(tipo)

    resposta = await client.post("/api/v1/moradores", json=_cadastro("admin"))

    assert resposta.status_code == 403


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_unidade_de_outro_condominio_responde_404(client, db, login_como, tipo):
    condominio, outro = await criar_condominio(db), await criar_condominio(db)
    unidade_alheia = await criar_unidade(db, condominio=outro)
    await login_como(tipo, condominio=condominio)

    resposta = await client.post("/api/v1/moradores", json=_cadastro("morador", unidade_id=str(unidade_alheia.id)))

    assert resposta.status_code == 404
    assert resposta.json()["detail"] == "Unidade não encontrada"


@pytest.mark.asyncio
async def test_cpf_ou_email_duplicado_retorna_409(client, db, login_como):
    condominio = await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=condominio)
    existente = await criar_usuario(db, "morador", unidade=unidade)
    await login_como("gestor", condominio=condominio)

    resposta = await client.post(
        "/api/v1/moradores",
        json=_cadastro("morador", unidade_id=str(unidade.id), email=existente.email),
    )

    assert resposta.status_code == 409


# ─── Desativação ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", [*GESTAO, "admin"])
async def test_desativa_usuario(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    await login_como(tipo, **({} if tipo == "admin" else {"condominio": condominio}))

    resposta = await client.delete(f"/api/v1/moradores/{vizinho.id}")

    assert resposta.status_code == 204
    assert (await _recarregar(db, vizinho.id)).ativo is False


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
@pytest.mark.parametrize("alvo_tipo", ["morador", "admin"])
async def test_desativar_usuario_de_outro_condominio_responde_404(client, db, login_como, tipo, alvo_tipo):
    condominio = await criar_condominio(db)
    alvo = await criar_usuario(db, alvo_tipo)
    await login_como(tipo, condominio=condominio)

    resposta = await client.delete(f"/api/v1/moradores/{alvo.id}")

    assert resposta.status_code == 404
    assert (await _recarregar(db, alvo.id)).ativo is True


# ─── Papéis sem gestão ────────────────────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["porteiro", "morador"])
async def test_porteiro_e_morador_nao_criam_nem_desativam(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    await login_como(tipo, condominio=condominio)

    criar = await client.post("/api/v1/moradores", json=_cadastro("morador"))
    desativar = await client.delete(f"/api/v1/moradores/{vizinho.id}")

    assert (criar.status_code, desativar.status_code) == (403, 403)
