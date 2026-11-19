"""morador unidade_id nullable para admin e porteiro

Revision ID: 001
Revises: 000
Create Date: 2026-05-21
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "001"
down_revision: Union[str, None] = "000"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("moradores", "unidade_id", existing_type=sa.UUID(), nullable=True)


def downgrade() -> None:
    op.alter_column("moradores", "unidade_id", existing_type=sa.UUID(), nullable=False)
