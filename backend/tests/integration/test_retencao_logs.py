"""O expurgo tira log de acesso antigo e deixa o recente e o audit log (D-23)."""
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from app.models.models import AuditLog, LogAcesso
from app.retention import expurgar_logs_acesso, limite_retencao
from tests.factories import criar_condominio, criar_log_acesso, criar_usuario


@pytest.mark.asyncio
async def test_expurgo_mantem_o_recente_e_o_instante_exato(db):
    agora = datetime(2026, 11, 6, 15, 0, tzinfo=timezone.utc)
    corte = limite_retencao(agora)
    condominio = await criar_condominio(db)
    antigo = await criar_log_acesso(db, condominio, data_hora=corte - timedelta(seconds=1))
    no_limite = await criar_log_acesso(db, condominio, data_hora=corte)
    recente = await criar_log_acesso(db, condominio, data_hora=agora - timedelta(days=1))
    id_antigo = antigo.public_id
    id_limite = no_limite.public_id
    id_recente = recente.public_id
    ator = await criar_usuario(db, "admin")
    db.add(
        AuditLog(
            ator_id=ator.id,
            acao="veiculo.listar",
            created_at=corte - timedelta(days=30),
        )
    )
    await db.commit()

    apagados = await expurgar_logs_acesso(db, agora)
    await db.commit()
    db.expire_all()

    restantes = set((await db.execute(select(LogAcesso.public_id))).scalars().all())
    auditoria = (await db.execute(select(AuditLog))).scalars().all()

    assert apagados == 1
    assert id_antigo not in restantes
    assert id_limite in restantes
    assert id_recente in restantes
    assert len(auditoria) == 1
    assert auditoria[0].acao == "veiculo.listar"
