"""Gestor e síndico criam e desativam usuários do próprio condomínio (specs `moradores` e `tenancy`)."""
import uuid

import pytest

from sqlalchemy import select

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


async def _recarregar(db, public_id) -> Morador:
    resultado = await db.execute(select(Morador).where(Morador.public_id == uuid.UUID(str(public_id))))
    return resultado.scalar_one()


# ─── Criação ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
async def test_cria_morador_com_unidade_do_condominio(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    unidade = await criar_unidade(db, condominio=condominio)
    await login_como(tipo, condominio=condominio)

    resposta = await client.post("/api/v1/moradores", json=_cadastro("morador", unidade_public_id=str(unidade.public_id)))

    assert resposta.status_code == 201, resposta.text
    corpo = resposta.json()
    assert corpo["condominio_public_id"] == str(condominio.public_id)
    assert corpo["unidade_public_id"] == str(unidade.public_id)
    criado = await _recarregar(db, corpo["public_id"])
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
    extra = {"condominio_public_id": str(outro.public_id)} if condominio_no_corpo == "outro" else {}

    resposta = await client.post("/api/v1/moradores", json=_cadastro(novo_tipo, **extra))

    assert resposta.status_code == 201, resposta.text
    assert resposta.json()["condominio_public_id"] == str(condominio.public_id)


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

    resposta = await client.post("/api/v1/moradores", json=_cadastro("morador", unidade_public_id=str(unidade_alheia.public_id)))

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
        json=_cadastro("morador", unidade_public_id=str(unidade.public_id), email=existente.email),
    )

    assert resposta.status_code == 409


# ─── Desativação ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", [*GESTAO, "admin"])
async def test_desativa_usuario(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    await login_como(tipo, **({} if tipo == "admin" else {"condominio": condominio}))

    resposta = await client.delete(f"/api/v1/moradores/{vizinho.public_id}")

    assert resposta.status_code == 204
    await db.refresh(vizinho)
    assert vizinho.ativo is False


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", GESTAO)
@pytest.mark.parametrize("alvo_tipo", ["morador", "admin"])
async def test_desativar_usuario_de_outro_condominio_responde_404(client, db, login_como, tipo, alvo_tipo):
    condominio = await criar_condominio(db)
    alvo = await criar_usuario(db, alvo_tipo)
    await login_como(tipo, condominio=condominio)

    resposta = await client.delete(f"/api/v1/moradores/{alvo.public_id}")

    assert resposta.status_code == 404
    await db.refresh(alvo)
    assert alvo.ativo is True


# ─── Papéis sem gestão ────────────────────────────────────────────────────────

@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["porteiro", "morador"])
async def test_porteiro_e_morador_nao_criam_nem_desativam(client, db, login_como, tipo):
    condominio = await criar_condominio(db)
    vizinho = await criar_usuario(db, "morador", condominio=condominio)
    await login_como(tipo, condominio=condominio)

    criar = await client.post("/api/v1/moradores", json=_cadastro("morador"))
    desativar = await client.delete(f"/api/v1/moradores/{vizinho.public_id}")

    assert (criar.status_code, desativar.status_code) == (403, 403)
