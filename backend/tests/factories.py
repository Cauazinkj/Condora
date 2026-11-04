"""
Factories de dados para testes de integração.

Cada função persiste (commit) o registro e devolve a entidade, para que a API
— que usa outra sessão — enxergue os dados. Campos únicos usam um contador.
"""
import itertools

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.roles import TIPOS_COM_UNIDADE, TIPOS_SO_COM_CONDOMINIO
from app.core.security import hash_password
from app.models.models import Bloco, Condominio, LogAcesso, Morador, Unidade

SENHA_PADRAO = "Senha@123"

_sequencia = itertools.count(1)
_hash_senha_padrao: str | None = None


def _hash(senha: str) -> str:
    global _hash_senha_padrao
    if senha != SENHA_PADRAO:
        return hash_password(senha)
    if _hash_senha_padrao is None:
        _hash_senha_padrao = hash_password(SENHA_PADRAO)
    return _hash_senha_padrao


async def _salvar(db: AsyncSession, entidade):
    db.add(entidade)
    await db.commit()
    await db.refresh(entidade)
    return entidade


async def criar_condominio(db: AsyncSession, **campos) -> Condominio:
    n = next(_sequencia)
    dados = {
        "nome": f"Condomínio {n}",
        "cnpj": f"{n:014d}",
        "endereco": f"Rua Teste, {n}",
        "cidade": "São Paulo",
        "estado": "SP",
        "cep": "01000-000",
    }
    return await _salvar(db, Condominio(**{**dados, **campos}))


async def criar_bloco(db: AsyncSession, condominio: Condominio | None = None, **campos) -> Bloco:
    condominio = condominio or await criar_condominio(db)
    dados = {"nome": f"Bloco {next(_sequencia)}", "total_andares": 5}
    return await _salvar(db, Bloco(condominio_id=condominio.id, **{**dados, **campos}))


async def criar_unidade(
    db: AsyncSession,
    bloco: Bloco | None = None,
    condominio: Condominio | None = None,
    **campos,
) -> Unidade:
    bloco = bloco or await criar_bloco(db, condominio)
    dados = {"numero": str(next(_sequencia)), "andar": 1}
    return await _salvar(db, Unidade(bloco_id=bloco.id, **{**dados, **campos}))


async def criar_usuario(
    db: AsyncSession,
    tipo: str = "morador",
    *,
    condominio: Condominio | None = None,
    unidade: Unidade | None = None,
    senha: str = SENHA_PADRAO,
    **campos,
) -> Morador:
    """Cria usuário seguindo as regras de tenant da spec `tenancy`."""
    condominio_id = None
    if tipo in TIPOS_COM_UNIDADE:
        unidade = unidade or await criar_unidade(db, condominio=condominio)
        condominio_id = (await db.get(Bloco, unidade.bloco_id)).condominio_id
    elif tipo in TIPOS_SO_COM_CONDOMINIO:
        condominio = condominio or await criar_condominio(db)
        condominio_id = condominio.id
        unidade = None
    else:
        unidade = None

    n = next(_sequencia)
    dados = {
        "nome": f"Usuário {tipo} {n}",
        "cpf": f"{n:011d}",
        "email": f"{tipo}{n}@teste.com",
        "telefone": "11999990000",
        "tipo": tipo,
        "ativo": True,
    }
    usuario = Morador(
        condominio_id=condominio_id,
        unidade_id=unidade.id if unidade else None,
        senha_hash=_hash(senha),
        **{**dados, **campos},
    )
    return await _salvar(db, usuario)


async def criar_log_acesso(db: AsyncSession, condominio: Condominio, **campos) -> LogAcesso:
    dados = {"tipo_acesso": "qr_code", "direcao": "entrada", "status": "permitido"}
    return await _salvar(db, LogAcesso(condominio_id=condominio.id, **{**dados, **campos}))
