"""Added product, flow_type

Revision ID: 4a6861a62593
Revises: b38bae1b1d55
Create Date: 2026-10-21 13:40:43.539778+00:00

"""

from collections.abc import Sequence

import sqlalchemy as sa
from sqlalchemy.orm import Session

from alembic import op
from src.app.api.products.storage.models import FlowType, Product

# revision identifiers, used by Alembic.
revision: str = "4a6861a62593"
down_revision: str | Sequence[str] | None = "bbe7da570bf3"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "flow_type",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("flow_type", sa.String(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id"),
        sa.UniqueConstraint("flow_type"),
    )

    op.create_table(
        "product",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(), nullable=False),
        sa.Column("max_amount", sa.Integer(), nullable=False),
        sa.Column("term_days", sa.Integer(), nullable=False),
        sa.Column("flow_type_id", sa.Integer(), nullable=False),
        sa.Column("interest_rate_daily", sa.Float(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.ForeignKeyConstraint(
            ["flow_type_id"],
            ["flow_type.id"],
        ),
    )

    op.create_check_constraint("max_amount_positive", "product", "max_amount > 0")
    op.create_check_constraint("term_days_positive", "product", "term_days > 0")
    # ### end Alembic commands ###
    # Добавление словарных данных
    flow_types = [
        FlowType(flow_type="Pioneer"),
        FlowType(flow_type="Repeater"),
    ]

    session = Session(bind=op.get_bind())
    for ft in flow_types:
        session.add(ft)
        session.commit()
        session.refresh(ft)

    flow_type_dict = {ft.flow_type: ft.id for ft in flow_types}
    products = [
        Product(
            name="MicroLoan",
            max_amount=3000000,
            term_days=30,
            interest_rate_daily=2.0,
            flow_type_id=flow_type_dict["Pioneer"],
        ),
        Product(
            name="QuickMoney",
            max_amount=1500000,
            term_days=15,
            interest_rate_daily=2.5,
            flow_type_id=flow_type_dict["Pioneer"],
        ),
        Product(
            name="ConsumerLoan",
            max_amount=50000000,
            term_days=90,
            interest_rate_daily=1.5,
            flow_type_id=flow_type_dict["Pioneer"],
        ),
        Product(
            name="LoyaltyLoan",
            max_amount=50000,
            term_days=60,
            interest_rate_daily=1.8,
            flow_type_id=flow_type_dict["Repeater"],
        ),
        Product(
            name="AdvantagePlus",
            max_amount=120000,
            term_days=90,
            interest_rate_daily=1.6,
            flow_type_id=flow_type_dict["Repeater"],
        ),
        Product(
            name="PrimeCredit",
            max_amount=150000,
            term_days=120,
            interest_rate_daily=1.4,
            flow_type_id=flow_type_dict["Repeater"],
        ),
    ]

    session = Session(bind=op.get_bind())
    for p in products:
        session.add(p)
        session.commit()


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("product")
    op.drop_table("flow_type")
    # ### end Alembic commands ###
