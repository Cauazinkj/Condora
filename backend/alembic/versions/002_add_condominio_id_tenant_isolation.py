"""add condominio_id para isolamento de tenant em moradores, visitantes e logs

Revision ID: 002
Revises: 001
Create Date: 2026-05-28

Por que isso importa:
- Sem condominio_id direto em moradores, qualquer query de listagem
  precisaria de múltiplos JOINs para filtrar por tenant.
- Com essa coluna, o filtro é um WHERE simples com índice — O(log n).
- Cada instância do backend pode isolar dados sem JOIN, essencial
  quando rodam múltiplas réplicas em escala horizontal.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("moradores", sa.Column("condominio_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_moradores_condominio_id",
        "moradores", "condominios",
        ["condominio_id"], ["id"],
    )
    op.create_index("ix_moradores_condominio_id", "moradores", ["condominio_id"])

    op.add_column("visitantes", sa.Column("condominio_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_visitantes_condominio_id",
        "visitantes", "condominios",
        ["condominio_id"], ["id"],
    )
    op.create_index("ix_visitantes_condominio_id", "visitantes", ["condominio_id"])

    op.add_column("logs_acesso", sa.Column("condominio_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "fk_logs_acesso_condominio_id",
        "logs_acesso", "condominios",
        ["condominio_id"], ["id"],
    )
    op.create_index("ix_logs_acesso_condominio_id", "logs_acesso", ["condominio_id"])


def downgrade() -> None:
    op.drop_index("ix_logs_acesso_condominio_id", table_name="logs_acesso")
    op.drop_constraint("fk_logs_acesso_condominio_id", "logs_acesso", type_="foreignkey")
    op.drop_column("logs_acesso", "condominio_id")

    op.drop_index("ix_visitantes_condominio_id", table_name="visitantes")
    op.drop_constraint("fk_visitantes_condominio_id", "visitantes", type_="foreignkey")
    op.drop_column("visitantes", "condominio_id")

    op.drop_index("ix_moradores_condominio_id", table_name="moradores")
    op.drop_constraint("fk_moradores_condominio_id", "moradores", type_="foreignkey")
    op.drop_column("moradores", "condominio_id")
