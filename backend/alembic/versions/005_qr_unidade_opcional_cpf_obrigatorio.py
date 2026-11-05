"""unidade do QR opcional e CPF do visitante obrigatório

Revision ID: 005
Revises: 004

Sem backfill: os bancos locais não têm visitante com CPF nulo.
Se algum tiver, o ALTER NOT NULL falha de propósito — não inventamos CPF.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "005"
down_revision: Union[str, None] = "004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("acessos_qr", "unidade_destino_id", existing_type=sa.UUID(), nullable=True)
    op.alter_column("visitantes", "cpf", existing_type=sa.String(length=14), nullable=False)


def downgrade() -> None:
    op.alter_column("visitantes", "cpf", existing_type=sa.String(length=14), nullable=True)
    op.alter_column("acessos_qr", "unidade_destino_id", existing_type=sa.UUID(), nullable=False)
