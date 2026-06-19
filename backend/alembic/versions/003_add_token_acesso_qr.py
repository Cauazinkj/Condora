"""add token_acesso em acessos_qr para validação na portaria

Revision ID: 003
Revises: 002
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "003"
down_revision: Union[str, None] = "002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("acessos_qr", sa.Column("token_acesso", sa.UUID(), nullable=True))
    op.create_index("ix_acessos_qr_token_acesso", "acessos_qr", ["token_acesso"], unique=True)
    op.alter_column("acessos_qr", "codigo_qr", existing_type=sa.String(500), nullable=True)


def downgrade() -> None:
    op.alter_column("acessos_qr", "codigo_qr", existing_type=sa.String(500), nullable=False)
    op.drop_index("ix_acessos_qr_token_acesso", table_name="acessos_qr")
    op.drop_column("acessos_qr", "token_acesso")
