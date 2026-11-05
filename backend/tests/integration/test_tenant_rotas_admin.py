"""Papel sem a operação recebe 403 igual para id existente e inexistente (D-11)."""
import uuid

import pytest

from tests.factories import criar_condominio, criar_usuario


@pytest.mark.asyncio
async def test_gestor_nao_descobre_se_o_id_de_admin_existe(client, db, login_como):
    condominio = await criar_condominio(db)
    morador = await criar_usuario(db, "morador", condominio=condominio)
    await login_como("gestor", condominio=condominio)

    blocos_existe = await client.get(f"/api/v1/condominios/{condominio.public_id}/blocos")
    blocos_ausente = await client.get(f"/api/v1/condominios/{uuid.uuid4()}/blocos")
    tipo_existe = await client.patch(
        f"/api/v1/admin/moradores/{morador.public_id}/tipo", json={"tipo": "porteiro"}
    )
    tipo_ausente = await client.patch(
        f"/api/v1/admin/moradores/{uuid.uuid4()}/tipo", json={"tipo": "porteiro"}
    )

    assert blocos_existe.status_code == blocos_ausente.status_code == 403
    assert blocos_existe.json() == blocos_ausente.json()
    assert tipo_existe.status_code == tipo_ausente.status_code == 403
    assert tipo_existe.json() == tipo_ausente.json()
