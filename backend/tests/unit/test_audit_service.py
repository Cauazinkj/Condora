"""`registrar_acao_admin` só grava admin e não carrega PII."""
from types import SimpleNamespace
from uuid import uuid4

import pytest

from app.services.audit_service import registrar_acao_admin


class _Sessao:
    def __init__(self):
        self.itens = []

    def add(self, item):
        self.itens.append(item)

    async def flush(self):
        return None


@pytest.mark.asyncio
async def test_gestor_nao_gera_log():
    sessao = _Sessao()
    gestor = SimpleNamespace(id=uuid4(), tipo="gestor")

    resultado = await registrar_acao_admin(sessao, gestor, "morador.atualizar", condominio_id=uuid4())

    assert resultado is None
    assert sessao.itens == []


@pytest.mark.asyncio
async def test_admin_grava_acao_e_condominio_sem_cpf():
    sessao = _Sessao()
    admin = SimpleNamespace(id=uuid4(), tipo="admin")
    condominio_id = uuid4()
    recurso = uuid4()

    log = await registrar_acao_admin(
        sessao,
        admin,
        "morador.atualizar",
        condominio_id=condominio_id,
        recurso_public_id=recurso,
    )

    assert log.ator_id == admin.id
    assert log.acao == "morador.atualizar"
    assert log.condominio_id == condominio_id
    assert log.recurso_public_id == recurso
    assert not hasattr(log, "cpf")
    assert "52998224725" not in str(log.acao)
