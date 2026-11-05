"""adiciona public_id nas tabelas expostas pela API

Revision ID: 006
Revises: 005

O default preenche linha que já exista com um UUID novo, diferente da PK.
Depois o default sai: o model passa a gerar o valor.
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "006"
down_revision: Union[str, None] = "005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

TABELAS = (
    "condominios",
    "blocos",
    "unidades",
    "moradores",
    "visitantes",
    "veiculos",
    "acessos_qr",
    "logs_acesso",
)


def upgrade() -> None:
    for tabela in TABELAS:
        op.add_column(
            tabela,
            sa.Column("public_id", sa.UUID(), nullable=False, server_default=sa.text("gen_random_uuid()")),
        )
        op.create_index(f"ix_{tabela}_public_id", tabela, ["public_id"], unique=True)
        op.alter_column(tabela, "public_id", server_default=None)


def downgrade() -> None:
    for tabela in reversed(TABELAS):
        op.drop_index(f"ix_{tabela}_public_id", table_name=tabela)
        op.drop_column(tabela, "public_id")
