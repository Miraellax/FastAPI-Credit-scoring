"""init

Revision ID: b38bae1b1d55
Revises:
Create Date: 2026-10-19 11:50:09.180012+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.orm import Session

from alembic import op
from src.app.api.user_data.storage.models import PGEmploymentType

# revision identifiers, used by Alembic.
revision: str = "b38bae1b1d55"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "employment_type",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("employment_type", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("employment_type"),
        sa.UniqueConstraint("id"),
    )
    op.create_table(
        "product",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("max_amount", sa.Integer(), nullable=False),
        sa.Column("term_days", sa.Integer(), nullable=False),
        sa.Column("interest_rate_daily", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_check_constraint("max_amount_positive", "product", "max_amount > 0")
    op.create_check_constraint("term_days_positive", "product", "term_days > 0")

    op.create_table(
        "client",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("phone", sa.BigInteger(), nullable=False),
        sa.Column("age", sa.Integer(), nullable=False),
        sa.Column("monthly_income", sa.Integer(), nullable=False),
        sa.Column("employment_type_id", sa.Integer(), nullable=False),
        sa.Column("has_property", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["employment_type_id"],
            ["employment_type.id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id"),
        sa.UniqueConstraint("phone"),
    )
    op.create_check_constraint(
        "char_length_11", "client", "CHAR_LENGTH(phone::TEXT) = 11"
    )
    op.create_check_constraint("first_digit_7", "client", "LEFT(phone::text, 1) = '7'")
    op.create_check_constraint(
        "age_between_1_and_119", "client", "age > 0 AND age < 120"
    )
    op.create_check_constraint(
        "monthly_income_positive", "client", "monthly_income > 0"
    )

    op.create_table(
        "history",
        sa.Column("loan_id", sa.String(), nullable=False),
        sa.Column("owner_id", sa.Integer(), nullable=False),
        sa.Column("product_name", sa.String(), nullable=False),
        sa.Column("amount", sa.Integer(), nullable=False),
        sa.Column("issue_date", sa.DateTime(), nullable=False),
        sa.Column("term_days", sa.Integer(), nullable=False),
        sa.Column("status", sa.Boolean(), nullable=False),
        sa.Column("close_date", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["owner_id"],
            ["client.id"],
        ),
        sa.PrimaryKeyConstraint("loan_id"),
        sa.UniqueConstraint("loan_id"),
        sa.UniqueConstraint("product_name"),
    )
    op.create_check_constraint("amount_positive", "history", "amount > 0")

    # ### end Alembic commands ###
    # Добавление словарных данных
    employment_types = [
        PGEmploymentType(employment_type="unemployed"),
        PGEmploymentType(employment_type="freelance"),
        PGEmploymentType(employment_type="full_time"),
    ]

    session = Session(bind=op.get_bind())
    for et in employment_types:
        session.add(et)
        session.commit()


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("history")
    op.drop_table("client")
    op.drop_table("product")
    op.drop_table("employment_type")
    # ### end Alembic commands ###
