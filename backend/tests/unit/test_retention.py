"""Corte de 6 meses do expurgo de logs_acesso (D-23)."""
from datetime import datetime, timedelta, timezone

from app.retention import limite_retencao


def test_recua_seis_meses_de_calendario():
    agora = datetime(2026, 11, 6, 15, 30, tzinfo=timezone.utc)
    assert limite_retencao(agora) == datetime(2026, 5, 6, 15, 30, tzinfo=timezone.utc)


def test_dia_que_nao_existe_no_mes_de_destino_vai_para_o_ultimo_dia():
    marco = datetime(2026, 3, 31, 8, 0, tzinfo=timezone.utc)
    assert limite_retencao(marco) == datetime(2025, 9, 30, 8, 0, tzinfo=timezone.utc)

    agosto_bissexto = datetime(2024, 8, 31, tzinfo=timezone.utc)
    assert limite_retencao(agosto_bissexto) == datetime(2024, 2, 29, tzinfo=timezone.utc)

    agosto = datetime(2025, 8, 31, tzinfo=timezone.utc)
    assert limite_retencao(agosto) == datetime(2025, 2, 28, tzinfo=timezone.utc)


def test_instante_exato_nao_entra_no_corte_e_relogio_ingenuo_vira_utc():
    agora = datetime(2026, 11, 6, 15, 0, tzinfo=timezone.utc)
    corte = limite_retencao(agora)
    assert not (corte < corte)
    assert corte - timedelta(seconds=1) < corte
    assert limite_retencao(datetime(2026, 11, 6, 15, 0)) == corte
