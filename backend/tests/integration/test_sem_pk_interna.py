"""Nenhuma resposta de recurso devolve a PK interna (spec `data-protection`, D-10)."""
import pytest

from tests.factories import criar_condominio, criar_log_acesso, criar_unidade

CHAVES_INTERNAS = {
    "id",
    "unidade_id",
    "condominio_id",
    "bloco_id",
    "visitante_id",
    "unidade_destino_id",
    "morador_id",
}


def _chaves(valor, achadas: set[str]) -> None:
    if isinstance(valor, dict):
        achadas.update(valor.keys())
        for item in valor.values():
            _chaves(item, achadas)
    elif isinstance(valor, list):
        for item in valor:
            _chaves(item, achadas)


@pytest.mark.asyncio
async def test_listagens_nao_expoem_pk_interna(client, db, login_como):
    condominio = await criar_condominio(db)
    await criar_unidade(db, condominio=condominio)
    await criar_log_acesso(db, condominio)
    gestor = await login_como("gestor", condominio=condominio)
    await client.post("/api/v1/visitantes", json={"nome": "Visita", "cpf": "52998224725"})

    rotas = [
        "/api/v1/moradores",
        "/api/v1/visitantes",
        "/api/v1/unidades",
        "/api/v1/veiculos",
        "/api/v1/portaria/acessos-recentes",
        f"/api/v1/moradores/{gestor.public_id}",
    ]
    for rota in rotas:
        resposta = await client.get(rota)
        assert resposta.status_code == 200, resposta.text
        achadas: set[str] = set()
        _chaves(resposta.json(), achadas)
        assert not (achadas & CHAVES_INTERNAS), f"{rota} expôs {achadas & CHAVES_INTERNAS}"
