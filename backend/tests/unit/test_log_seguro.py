"""Log de aplicação não leva CPF, senha nem JWT."""
import logging

from app.core.log_seguro import instalar, redigir

JWT = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIn0.assinatura"


def test_redigir_troca_senha_cpf_e_jwt():
    linha = redigir(f"falha password=Segredo1 senha_hash=abc cpf=529.982.247-25 Bearer {JWT}")
    assert "Segredo1" not in linha
    assert "senha_hash=abc" not in linha
    assert "529" not in linha
    assert "eyJ" not in linha
    assert "password=[redigido]" in linha
    assert "senha_hash=[redigido]" in linha
    assert "***.***.***-**" in linha
    assert "[token]" in linha


def test_filtro_limpo_chega_no_handler(caplog):
    instalar()
    with caplog.at_level(logging.INFO):
        logging.getLogger("condora.teste").info("login password=%s %s", "Segredo1", JWT)
    assert "Segredo1" not in caplog.text
    assert "eyJ" not in caplog.text
    assert "password=[redigido]" in caplog.text
