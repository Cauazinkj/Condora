"""As factories precisam respeitar as regras de tenant, senão os testes mentem."""
import pytest

from app.core.security import verify_password
from app.models.models import Bloco
from tests.factories import SENHA_PADRAO, criar_condominio, criar_unidade, criar_usuario


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["morador", "sindico"])
async def test_residente_herda_condominio_da_unidade(db, tipo):
    unidade = await criar_unidade(db)
    usuario = await criar_usuario(db, tipo, unidade=unidade)
    bloco = await db.get(Bloco, unidade.bloco_id)

    assert usuario.unidade_id == unidade.id
    assert usuario.condominio_id == bloco.condominio_id


@pytest.mark.asyncio
@pytest.mark.parametrize("tipo", ["porteiro", "gestor"])
async def test_equipe_pertence_ao_condominio_sem_unidade(db, tipo):
    condominio = await criar_condominio(db)
    usuario = await criar_usuario(db, tipo, condominio=condominio)

    assert usuario.condominio_id == condominio.id
    assert usuario.unidade_id is None


@pytest.mark.asyncio
async def test_admin_nao_pertence_a_condominio(db):
    admin = await criar_usuario(db, "admin")

    assert admin.condominio_id is None
    assert admin.unidade_id is None


@pytest.mark.asyncio
async def test_morador_no_condominio_informado(db):
    condominio = await criar_condominio(db)
    usuario = await criar_usuario(db, "morador", condominio=condominio)

    assert usuario.condominio_id == condominio.id


@pytest.mark.asyncio
async def test_usuarios_tem_cpf_e_email_unicos_e_senha_padrao(db):
    a = await criar_usuario(db, "morador")
    b = await criar_usuario(db, "morador")

    assert a.cpf != b.cpf
    assert a.email != b.email
    assert verify_password(SENHA_PADRAO, a.senha_hash)
