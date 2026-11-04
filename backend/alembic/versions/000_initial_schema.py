"""schema inicial (tabelas base antes da 001)

Revision ID: 000
Revises:
Create Date: 2026-11-04

Até aqui as tabelas eram criadas pelo create_all no startup. Esta migration
recria esse estado inicial para que `alembic upgrade head` funcione num banco
vazio. As colunas adicionadas por 001–003 (unidade nullable, condominio_id,
token_acesso) ficam de fora de propósito.

Banco criado pelo create_all antigo: rodar `alembic stamp head` uma vez.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "000"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "condominios",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("nome", sa.String(200), nullable=False),
        sa.Column("cnpj", sa.String(18), nullable=False, unique=True),
        sa.Column("endereco", sa.String(300), nullable=False),
        sa.Column("cidade", sa.String(100), nullable=False),
        sa.Column("estado", sa.String(2), nullable=False),
        sa.Column("cep", sa.String(9), nullable=False),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "blocos",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("condominio_id", sa.UUID(), sa.ForeignKey("condominios.id"), nullable=False),
        sa.Column("nome", sa.String(100), nullable=False),
        sa.Column("total_andares", sa.Integer(), nullable=False),
    )

    op.create_table(
        "unidades",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("bloco_id", sa.UUID(), sa.ForeignKey("blocos.id"), nullable=False),
        sa.Column("numero", sa.String(20), nullable=False),
        sa.Column("tipo", sa.String(50), nullable=False),
        sa.Column("andar", sa.Integer(), nullable=False),
    )

    op.create_table(
        "moradores",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("unidade_id", sa.UUID(), sa.ForeignKey("unidades.id"), nullable=False),
        sa.Column("nome", sa.String(200), nullable=False),
        sa.Column("cpf", sa.String(14), nullable=False, unique=True),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("telefone", sa.String(20), nullable=True),
        sa.Column("senha_hash", sa.String(255), nullable=False),
        sa.Column("tipo", sa.String(20), nullable=False),
        sa.Column("foto_url", sa.String(500), nullable=True),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "veiculos",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("morador_id", sa.UUID(), sa.ForeignKey("moradores.id"), nullable=False),
        sa.Column("placa", sa.String(10), nullable=False, unique=True),
        sa.Column("modelo", sa.String(100), nullable=False),
        sa.Column("cor", sa.String(50), nullable=False),
        sa.Column("tag_rfid", sa.String(100), nullable=True, unique=True),
        sa.Column("ativo", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "visitantes",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("nome", sa.String(200), nullable=False),
        sa.Column("cpf", sa.String(14), nullable=True),
        sa.Column("telefone", sa.String(20), nullable=True),
        sa.Column("foto_url", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "acessos_qr",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("visitante_id", sa.UUID(), sa.ForeignKey("visitantes.id"), nullable=False),
        sa.Column("unidade_destino_id", sa.UUID(), sa.ForeignKey("unidades.id"), nullable=False),
        sa.Column("morador_autorizador_id", sa.UUID(), sa.ForeignKey("moradores.id"), nullable=False),
        sa.Column("codigo_qr", sa.String(500), nullable=False, unique=True),
        sa.Column("valido_de", sa.DateTime(timezone=True), nullable=False),
        sa.Column("valido_ate", sa.DateTime(timezone=True), nullable=False),
        sa.Column("usado", sa.Boolean(), nullable=False),
        sa.Column("observacao", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "logs_acesso",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("morador_id", sa.UUID(), sa.ForeignKey("moradores.id"), nullable=True),
        sa.Column("visitante_id", sa.UUID(), sa.ForeignKey("visitantes.id"), nullable=True),
        sa.Column("veiculo_id", sa.UUID(), sa.ForeignKey("veiculos.id"), nullable=True),
        sa.Column("tipo_acesso", sa.String(20), nullable=False),
        sa.Column("direcao", sa.String(10), nullable=False),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("observacao", sa.Text(), nullable=True),
        sa.Column("data_hora", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_logs_acesso_data_hora", "logs_acesso", ["data_hora"])


def downgrade() -> None:
    op.drop_index("ix_logs_acesso_data_hora", table_name="logs_acesso")
    op.drop_table("logs_acesso")
    op.drop_table("acessos_qr")
    op.drop_table("visitantes")
    op.drop_table("veiculos")
    op.drop_table("moradores")
    op.drop_table("unidades")
    op.drop_table("blocos")
    op.drop_table("condominios")
