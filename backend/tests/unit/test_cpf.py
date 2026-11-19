"""Máscara de CPF (spec `data-protection`, D-15)."""
from app.core.cpf import mask_cpf


def test_mascara_mostra_so_os_dois_ultimos_digitos():
    assert mask_cpf("52998224725") == "***.***.***-25"


def test_mascara_ignora_pontuacao():
    assert mask_cpf("529.982.247-25") == "***.***.***-25"


def test_mascara_com_menos_de_dois_digitos_completa_com_asterisco():
    assert mask_cpf("7") == "***.***.***-*7"
