"""adiciona quem cadastrou o visitante

Revision ID: 004
Revises: 003

A listagem do morador precisa saber quem cadastrou. A coluna nasce nula:
visitante antigo não tem autor conhecido, e não há seeder inventando um.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "004"
down_revision: Union[str, None] = "003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("visitantes", sa.Column("registrado_por_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_visitantes_registrado_por_id",
        "visitantes",
        "moradores",
        ["registrado_por_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index("ix_visitantes_registrado_por_id", "visitantes", ["registrado_por_id"])


def downgrade() -> None:
    op.drop_index("ix_visitantes_registrado_por_id", table_name="visitantes")
    op.drop_constraint("fk_visitantes_registrado_por_id", "visitantes", type_="foreignkey")
    op.drop_column("visitantes", "registrado_por_id")
