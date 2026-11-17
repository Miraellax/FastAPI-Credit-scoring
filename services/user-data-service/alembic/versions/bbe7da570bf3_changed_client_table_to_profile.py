"""Changed Client table to Profile

Revision ID: bbe7da570bf3
Revises: 4a6861a62593
Create Date: 2026-11-14 12:35:48.819282+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "bbe7da570bf3"
down_revision: str | Sequence[str] | None = "b38bae1b1d55"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.rename_table("client", "profile")
    op.alter_column("profile", "phone", existing_type=sa.BIGINT, type_=sa.String)


def downgrade() -> None:
    """Downgrade schema."""
    op.rename_table("profile", "client")
    op.alter_column("client", "phone", existing_type=sa.String, type_=sa.BIGINT)
