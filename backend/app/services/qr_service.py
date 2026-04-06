"""
Service de QR Code - lógica de negócio isolada.

Por que usar a camada Service?
- Endpoints (routers) não devem ter lógica de negócio
- Services são reutilizáveis por múltiplos endpoints
- Facilitam testes unitários (sem precisar do HTTP)
"""
import base64
import io
import uuid
from datetime import datetime, timezone

import qrcode
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.models import AcessoQR, Morador
from app.schemas.schemas import AcessoQRCreate


class QRCodeService:

    @staticmethod
    def gerar_imagem_qr(dados: str) -> str:
        """
        Gera um QR Code e retorna como base64.
        O frontend pode exibir direto: <img src="data:image/png;base64,...">
        """
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,  # Alta tolerância a erros
            box_size=10,
            border=4,
        )
        qr.add_data(dados)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        return base64.b64encode(buffer.getvalue()).decode("utf-8")

    @staticmethod
    async def criar_acesso_qr(
        db: AsyncSession,
        dados: AcessoQRCreate,
        morador_id: uuid.UUID,
    ) -> AcessoQR:
        """
        Cria um QR Code de acesso para visitante.
        O morador logado é automaticamente o autorizador.
        """
        # Gera um token único para o QR
        token_unico = str(uuid.uuid4())
        imagem_base64 = QRCodeService.gerar_imagem_qr(token_unico)

        acesso = AcessoQR(
            visitante_id=dados.visitante_id,
            unidade_destino_id=dados.unidade_destino_id,
            morador_autorizador_id=morador_id,
            codigo_qr=imagem_base64,
            valido_de=dados.valido_de,
            valido_ate=dados.valido_ate,
            observacao=dados.observacao,
        )
        db.add(acesso)
        await db.flush()  # Persiste sem commitar (o commit vem no Depends(get_db))
        return acesso

    @staticmethod
    async def validar_qr(db: AsyncSession, codigo: str) -> dict:
        """
        Valida um QR Code na portaria.
        Retorna status e informações do visitante.
        """
        result = await db.execute(
            select(AcessoQR).where(AcessoQR.codigo_qr == codigo)
        )
        acesso = result.scalar_one_or_none()

        if not acesso:
            return {"valido": False, "motivo": "QR Code não encontrado"}

        agora = datetime.now(timezone.utc)

        if acesso.usado:
            return {"valido": False, "motivo": "QR Code já foi utilizado"}

        if agora < acesso.valido_de:
            return {"valido": False, "motivo": "QR Code ainda não está válido"}

        if agora > acesso.valido_ate:
            return {"valido": False, "motivo": "QR Code expirado"}

        # Marca como usado (acesso de uso único)
        acesso.usado = True
        return {
            "valido": True,
            "visitante_id": str(acesso.visitante_id),
            "unidade_destino_id": str(acesso.unidade_destino_id),
        }
