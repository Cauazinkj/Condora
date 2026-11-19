"""cria audit_logs das ações de admin

Revision ID: 007
Revises: 006

Sem PII: ator, ação, condomínio, public_id do recurso e horário.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "007"
down_revision: Union[str, None] = "006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "audit_logs",
        sa.Column("id", sa.UUID(), primary_key=True),
        sa.Column("ator_id", sa.UUID(), sa.ForeignKey("moradores.id"), nullable=False),
        sa.Column("acao", sa.String(length=80), nullable=False),
        sa.Column("condominio_id", sa.UUID(), sa.ForeignKey("condominios.id"), nullable=True),
        sa.Column("recurso_public_id", sa.UUID(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_audit_logs_ator_id", "audit_logs", ["ator_id"])
    op.create_index("ix_audit_logs_condominio_id", "audit_logs", ["condominio_id"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_condominio_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_ator_id", table_name="audit_logs")
    op.drop_table("audit_logs")
