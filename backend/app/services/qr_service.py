"""
Service de QR Code - lógica de negócio isolada.
"""
import base64
import io
import uuid
from datetime import datetime, timezone

import qrcode
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.cpf import mask_cpf
from app.models.models import AcessoQR, Bloco, Unidade, Visitante
from app.schemas.schemas import AcessoQRCreate


class QRCodeService:

    @staticmethod
    def gerar_imagem_qr(dados: str) -> str:
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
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
        visitante_id: uuid.UUID,
        unidade_destino_id: uuid.UUID | None,
    ) -> tuple[AcessoQR, str]:
        token_acesso = uuid.uuid4()
        imagem_base64 = QRCodeService.gerar_imagem_qr(str(token_acesso))

        acesso = AcessoQR(
            visitante_id=visitante_id,
            unidade_destino_id=unidade_destino_id,
            morador_autorizador_id=morador_id,
            token_acesso=token_acesso,
            codigo_qr=None,
            valido_de=dados.valido_de,
            valido_ate=dados.valido_ate,
            observacao=dados.observacao,
        )
        db.add(acesso)
        await db.flush()

        result = await db.execute(
            select(AcessoQR)
            .where(AcessoQR.id == acesso.id)
            .options(selectinload(AcessoQR.visitante))
        )
        acesso = result.scalar_one()
        return acesso, imagem_base64

    @staticmethod
    async def validar_qr(db: AsyncSession, codigo: str, condominio_id: uuid.UUID | None) -> dict:
        try:
            token = uuid.UUID(codigo.strip())
        except (ValueError, TypeError):
            return {"valido": False, "motivo": "Código inválido"}

        result = await db.execute(
            select(AcessoQR)
            .where(AcessoQR.token_acesso == token)
            .options(
                selectinload(AcessoQR.visitante),
                selectinload(AcessoQR.unidade_destino).selectinload(Unidade.bloco),
            )
        )
        acesso = result.scalar_one_or_none()

        if not acesso:
            return {"valido": False, "motivo": "QR Code não encontrado"}

        visitante = acesso.visitante
        if condominio_id is None or visitante is None or visitante.condominio_id != condominio_id:
            return {"valido": False, "motivo": "QR Code não encontrado"}

        agora = datetime.now(timezone.utc)

        if acesso.usado:
            return {"valido": False, "motivo": "QR Code já foi utilizado", "visitante_id": acesso.visitante_id}

        if agora < acesso.valido_de:
            return {"valido": False, "motivo": "QR Code ainda não está válido", "visitante_id": acesso.visitante_id}

        if agora > acesso.valido_ate:
            return {"valido": False, "motivo": "QR Code expirado", "visitante_id": acesso.visitante_id}

        acesso.usado = True

        unidade = acesso.unidade_destino
        bloco = await db.get(Bloco, unidade.bloco_id) if unidade else None
        bloco_nome = bloco.nome if bloco else ""

        return {
            "valido": True,
            "visitante_id": acesso.visitante_id,
            "visitante_public_id": visitante.public_id if visitante else None,
            "unidade_destino_public_id": unidade.public_id if unidade else None,
            "visitante": {
                "public_id": visitante.public_id,
                "nome": visitante.nome,
                "cpf": mask_cpf(visitante.cpf),
            }
            if visitante
            else None,
            "unidade": {
                "numero": unidade.numero,
                "bloco": bloco_nome,
            }
            if unidade
            else None,
        }
