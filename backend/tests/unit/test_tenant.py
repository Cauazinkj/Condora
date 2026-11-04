"""`pertence_ao_tenant` e `get_in_tenant_or_404` (spec `tenancy`, D-11)."""
import uuid
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app.core.deps import get_in_tenant_or_404, pertence_ao_tenant

CONDOMINIO_A = uuid.uuid4()
CONDOMINIO_B = uuid.uuid4()


def _usuario(tipo: str, condominio_id):
    return SimpleNamespace(tipo=tipo, condominio_id=condominio_id)


def test_admin_pertence_a_qualquer_tenant():
    admin = _usuario("admin", None)
    assert pertence_ao_tenant(admin, CONDOMINIO_A) is True
    assert pertence_ao_tenant(admin, None) is True


def test_mesmo_condominio_pertence():
    gestor = _usuario("gestor", CONDOMINIO_A)
    assert pertence_ao_tenant(gestor, CONDOMINIO_A) is True


def test_outro_condominio_nao_pertence():
    gestor = _usuario("gestor", CONDOMINIO_A)
    assert pertence_ao_tenant(gestor, CONDOMINIO_B) is False


def test_condominio_nulo_dos_dois_lados_nao_e_o_mesmo_tenant():
    gestor = _usuario("gestor", None)
    assert pertence_ao_tenant(gestor, None) is False


def test_get_devolve_recurso_do_proprio_tenant():
    recurso = object()
    assert get_in_tenant_or_404(_usuario("sindico", CONDOMINIO_A), recurso, CONDOMINIO_A, "Morador não encontrado") is recurso


def test_get_de_admin_devolve_recurso_de_outro_tenant():
    recurso = object()
    assert get_in_tenant_or_404(_usuario("admin", None), recurso, CONDOMINIO_B, "Morador não encontrado") is recurso


@pytest.mark.parametrize(
    "usuario, condominio_id",
    [
        (_usuario("gestor", CONDOMINIO_A), CONDOMINIO_B),
        (_usuario("gestor", None), None),
        (_usuario("admin", None), CONDOMINIO_A),
    ],
)
def test_recurso_ausente_responde_404_com_o_detail_pedido(usuario, condominio_id):
    with pytest.raises(HTTPException) as erro:
        get_in_tenant_or_404(usuario, None, condominio_id, "Visitante não encontrado")
    assert erro.value.status_code == 404
    assert erro.value.detail == "Visitante não encontrado"


def test_outro_tenant_tem_o_mesmo_404_de_recurso_ausente():
    gestor = _usuario("gestor", CONDOMINIO_A)
    with pytest.raises(HTTPException) as ausente:
        get_in_tenant_or_404(gestor, None, CONDOMINIO_A, "Morador não encontrado")
    with pytest.raises(HTTPException) as alheio:
        get_in_tenant_or_404(gestor, object(), CONDOMINIO_B, "Morador não encontrado")
    assert (ausente.value.status_code, ausente.value.detail) == (alheio.value.status_code, alheio.value.detail)
