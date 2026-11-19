"""Validação de `tipo` nos schemas (spec `auth`, cenário "Unknown role rejected")."""
import pytest
from pydantic import ValidationError

from app.core.roles import TIPOS_VALIDOS
from app.schemas.schemas import MoradorCreate, TipoUpdateRequest

CADASTRO = {
    "nome": "Fulano de Tal",
    "cpf": "529.982.247-25",
    "email": "fulano@teste.com",
    "password": "Senha@123",
}
TIPOS_DESCONHECIDOS = ["zelador", "Gestor", "superadmin", ""]


def test_papeis_suportados_sao_os_cinco_do_mvp():
    assert TIPOS_VALIDOS == {"admin", "gestor", "sindico", "porteiro", "morador"}


@pytest.mark.parametrize("tipo", sorted(TIPOS_VALIDOS))
def test_cadastro_aceita_papeis_suportados(tipo):
    assert MoradorCreate(**CADASTRO, tipo=tipo).tipo == tipo


@pytest.mark.parametrize("tipo", TIPOS_DESCONHECIDOS)
def test_cadastro_rejeita_tipo_desconhecido(tipo):
    with pytest.raises(ValidationError, match="Tipo inválido"):
        MoradorCreate(**CADASTRO, tipo=tipo)


def test_cadastro_sem_tipo_cria_morador():
    assert MoradorCreate(**CADASTRO).tipo == "morador"


@pytest.mark.parametrize("tipo", sorted(TIPOS_VALIDOS))
def test_troca_de_papel_aceita_papeis_suportados(tipo):
    assert TipoUpdateRequest(tipo=tipo).tipo == tipo


@pytest.mark.parametrize("tipo", TIPOS_DESCONHECIDOS)
def test_troca_de_papel_rejeita_tipo_desconhecido(tipo):
    with pytest.raises(ValidationError, match="Tipo inválido"):
        TipoUpdateRequest(tipo=tipo)
