"""Ação de admin em dado de condomínio gera audit log sem PII (spec `tenancy`, D-16)."""
from sqlalchemy import select

import pytest

from app.models.models import AuditLog
from tests.factories import criar_usuario

CPF = "52998224725"


@pytest.mark.asyncio
async def test_admin_que_altera_morador_gera_log_sem_pii(client, db, login_como):
    pessoa = await criar_usuario(db, "morador", cpf=CPF)
    admin = await login_como("admin")

    resposta = await client.patch(
        f"/api/v1/moradores/{pessoa.public_id}", json={"telefone": "11988887777"}
    )

    assert resposta.status_code == 200, resposta.text
    logs = (await db.execute(select(AuditLog).where(AuditLog.acao == "morador.atualizar"))).scalars().all()
    assert len(logs) == 1
    log = logs[0]
    assert log.ator_id == admin.id
    assert log.condominio_id == pessoa.condominio_id
    assert log.recurso_public_id == pessoa.public_id
    assert log.created_at is not None
    texto = f"{log.acao} {log.ator_id} {log.condominio_id} {log.recurso_public_id}"
    assert CPF not in texto
    assert "Senha" not in texto
    assert "token" not in texto.lower()


@pytest.mark.asyncio
async def test_gestor_no_proprio_condominio_nao_gera_audit(client, db, login_como):
    gestor = await login_como("gestor")

    resposta = await client.patch(
        f"/api/v1/moradores/{gestor.public_id}", json={"telefone": "11977776666"}
    )

    assert resposta.status_code == 200, resposta.text
    logs = (await db.execute(select(AuditLog))).scalars().all()
    assert list(logs) == []
