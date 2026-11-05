"""Cenários da spec `auth` (openspec/specs/auth/spec.md) contra a API real."""
import pytest

from app.core import redis as redis_client
from app.core.config import get_settings
from app.core.security import decode_token
from tests.factories import SENHA_PADRAO, criar_usuario
from tests.integration.conftest import fazer_login

COOKIES_DE_SESSAO = ("access_token", "refresh_token", "user_tipo")


def _set_cookies(resposta) -> dict[str, str]:
    """Cabeçalhos Set-Cookie indexados pelo nome do cookie."""
    return {h.split("=", 1)[0]: h for h in resposta.headers.get_list("set-cookie")}


# ─── Login ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_login_com_sucesso_define_cookies_httponly(client, db):
    usuario = await criar_usuario(db, "morador")

    resposta = await fazer_login(client, usuario.email)

    assert resposta.status_code == 200
    assert resposta.json() == {"tipo": "morador"}
    cookies = _set_cookies(resposta)
    assert set(COOKIES_DE_SESSAO) <= set(cookies)
    assert "httponly" in cookies["access_token"].lower()
    assert "httponly" in cookies["refresh_token"].lower()
    assert "access_token" not in resposta.text


@pytest.mark.asyncio
@pytest.mark.parametrize("email, senha", [("existe", "senha-errada"), ("ninguem@teste.com", SENHA_PADRAO)])
async def test_credenciais_invalidas_retornam_401_e_contam_tentativa(client, db, email, senha):
    usuario = await criar_usuario(db, "morador")
    email = usuario.email if email == "existe" else email

    resposta = await fazer_login(client, email, senha)

    assert resposta.status_code == 401
    assert resposta.json()["detail"] == "Credenciais inválidas"
    r = await redis_client.get_redis()
    assert await r.get("ratelimit:127.0.0.1") == "1"


@pytest.mark.asyncio
async def test_apos_10_falhas_login_e_bloqueado_com_429(client, db):
    usuario = await criar_usuario(db, "morador")
    for _ in range(10):
        assert (await fazer_login(client, usuario.email, "errada")).status_code == 401

    resposta = await fazer_login(client, usuario.email)

    assert resposta.status_code == 429


@pytest.mark.asyncio
async def test_usuario_inativo_nao_loga(client, db):
    usuario = await criar_usuario(db, "morador", ativo=False)

    resposta = await fazer_login(client, usuario.email)

    assert resposta.status_code == 401


# ─── Token e perfil ───────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_token_do_porteiro_carrega_condominio_id(client, login_como):
    porteiro = await login_como("porteiro")

    payload = decode_token(client.cookies["access_token"])

    assert payload["type"] == "access"
    assert payload["tipo"] == "porteiro"
    assert payload["sub"] == str(porteiro.id)
    assert payload["condominio_id"] == str(porteiro.condominio_id)
    assert payload["jti"]


@pytest.mark.asyncio
async def test_me_aceita_bearer_header(client, db, login_como):
    usuario = await login_como("sindico")
    token = client.cookies["access_token"]
    client.cookies.clear()

    resposta = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})

    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["public_id"] == str(usuario.public_id)
    assert "id" not in corpo
    assert "condominio_id" not in corpo


# ─── Refresh ──────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_refresh_valido_renova_cookies(client, login_como):
    await login_como("morador")
    access_antigo = client.cookies["access_token"]

    resposta = await client.post("/api/v1/auth/refresh")

    assert resposta.status_code == 204
    assert {"access_token", "refresh_token"} <= set(_set_cookies(resposta))
    assert client.cookies["access_token"] != access_antigo
    assert (await client.get("/api/v1/auth/me")).status_code == 200


@pytest.mark.asyncio
async def test_refresh_sem_cookie_retorna_401(client):
    resposta = await client.post("/api/v1/auth/refresh")

    assert resposta.status_code == 401


# ─── Logout ───────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_logout_limpa_cookies_e_invalida_tokens_antigos(client, login_como):
    await login_como("morador")
    access_antigo = client.cookies["access_token"]
    refresh_antigo = client.cookies["refresh_token"]

    resposta = await client.post("/api/v1/auth/logout")

    assert resposta.status_code == 204
    assert "access_token" not in client.cookies

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {access_antigo}"})
    assert me.status_code == 401
    assert me.json()["detail"] == "Sessão encerrada"

    client.cookies.set("refresh_token", refresh_antigo)
    refresh = await client.post("/api/v1/auth/refresh")
    assert refresh.status_code == 401
    assert refresh.json()["detail"] == "Sessão encerrada"


# ─── Bootstrap do primeiro admin ──────────────────────────────────────────────

@pytest.mark.asyncio
async def test_setup_cria_primeiro_admin_uma_unica_vez(client):
    dados = {
        "nome": "Admin",
        "email": "admin@condora.com",
        "password": SENHA_PADRAO,
        "setup_key": get_settings().SETUP_KEY,
    }

    primeiro = await client.post("/api/v1/admin/setup", json=dados)
    segundo = await client.post("/api/v1/admin/setup", json={**dados, "email": "outro@condora.com"})

    assert primeiro.status_code == 201, primeiro.text
    assert primeiro.json()["tipo"] == "admin"
    assert segundo.status_code == 409


@pytest.mark.asyncio
async def test_setup_com_chave_errada_e_negado(client):
    resposta = await client.post(
        "/api/v1/admin/setup",
        json={"nome": "X", "email": "x@condora.com", "password": "x", "setup_key": "errada"},
    )

    assert resposta.status_code == 403
