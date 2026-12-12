"""add 1c fields to products

Revision ID: 858ce769aa41
Revises: 621ddb136d2f
Create Date: 2026-12-11 16:12:20.591667

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '858ce769aa41'
down_revision: Union[str, Sequence[str], None] = '621ddb136d2f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # sa.true() вместо text('1'): работает и в SQLite, и в PostgreSQL.
    # Существующие товары получают is_active = true; stock остаётся NULL (виден).
    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.add_column(sa.Column('sku', sa.String(length=50), nullable=True))
        batch_op.add_column(sa.Column('stock', sa.Integer(), nullable=True))
        batch_op.add_column(sa.Column('is_active', sa.Boolean(), server_default=sa.true(), nullable=False))
        batch_op.add_column(sa.Column('synced_at', sa.DateTime(), nullable=True))
        batch_op.create_index(batch_op.f('ix_products_sku'), ['sku'], unique=True)


def downgrade() -> None:
    """Downgrade schema."""
    with op.batch_alter_table('products', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_products_sku'))
        batch_op.drop_column('synced_at')
        batch_op.drop_column('is_active')
        batch_op.drop_column('stock')
        batch_op.drop_column('sku')
