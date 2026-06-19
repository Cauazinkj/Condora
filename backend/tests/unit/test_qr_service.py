"""
Testes do QRCodeService.

Por que testar o service e não o endpoint?
- Services têm lógica pura de negócio, fácil de testar
- Não precisam de HTTP (mais rápido)
- Se o service funciona, o endpoint provavelmente também funciona

Bom hábito: escreva testes JUNTO com o código, não depois.
"""
import pytest
from app.services.qr_service import QRCodeService


def test_gerar_imagem_qr_retorna_base64():
    """QR gerado deve ser uma string base64 válida."""
    resultado = QRCodeService.gerar_imagem_qr("token-de-teste-123")

    assert isinstance(resultado, str)
    assert len(resultado) > 100  # Base64 de uma imagem PNG sempre é grande

    # Verifica que é base64 válido tentando decodificar
    import base64
    try:
        decoded = base64.b64decode(resultado)
        # PNG começa com esses bytes
        assert decoded[:4] == b"\x89PNG"
    except Exception:
        pytest.fail("O resultado não é um base64 válido de imagem PNG")


def test_gerar_imagem_qr_dados_diferentes_geram_qrs_diferentes():
    """Dados diferentes devem gerar QR Codes diferentes."""
    qr1 = QRCodeService.gerar_imagem_qr("token-um")
    qr2 = QRCodeService.gerar_imagem_qr("token-dois")
    assert qr1 != qr2


def test_gerar_imagem_qr_codifica_token_uuid():
    """Token UUID usado na portaria deve gerar imagem válida."""
    import uuid

    token = str(uuid.uuid4())
    resultado = QRCodeService.gerar_imagem_qr(token)
    assert isinstance(resultado, str)
    assert len(resultado) > 100
