from datetime import date
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import Mapped, declarative_base, mapped_column

Base = declarative_base()
base_metadata = Base.metadata


class Client(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "client"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, nullable=False, unique=True
    )
    phone: Mapped[int] = mapped_column(
        BigInteger,
        CheckConstraint("CHAR_LENGTH(phone::TEXT) = 11", name="char_length_11"),
        CheckConstraint("LEFT(phone::text, 1) = '7'", name="first_digit_7"),
        nullable=False,
        unique=True,
    )
    age: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("age > 0 AND age < 120", name="age_between_1_and_119"),
        nullable=False,
    )
    monthly_income: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("monthly_income >= 0", name="monthly_income_positive"),
        nullable=False,
    )
    employment_type_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employment_type.id"), nullable=False
    )
    has_property: Mapped[bool] = mapped_column(Boolean, nullable=False)


class EmploymentType(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "employment_type"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, nullable=False, unique=True
    )
    employment_type: Mapped[str] = mapped_column(String, nullable=False, unique=True)


class History(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "history"

    loan_id: Mapped[str] = mapped_column(
        String, primary_key=True, nullable=False, unique=True
    )
    owner_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("client.id"), nullable=False
    )
    product_name: Mapped[str] = mapped_column(String, nullable=False)
    amount: Mapped[int] = mapped_column(
        Integer, CheckConstraint("amount > 0", name="amount_positive"), nullable=False
    )
    issue_date: Mapped[date] = mapped_column(DateTime, nullable=False)
    term_days: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[bool] = mapped_column(Boolean, nullable=False)
    close_date: Mapped[date] = mapped_column(DateTime, nullable=True)


class Product(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "product"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, nullable=False, unique=True
    )
    name: Mapped[str] = mapped_column(String, nullable=False, unique=True)
    max_amount: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("max_amount > 0", name="max_amount_positive"),
        nullable=False,
    )
    term_days: Mapped[int] = mapped_column(
        Integer,
        CheckConstraint("term_days > 0", name="term_days_positive"),
        nullable=False,
    )
    interest_rate_daily: Mapped[Decimal] = mapped_column(Float, nullable=False)
    flow_type_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("flow_type.id"), nullable=False
    )


class FlowType(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "flow_type"

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, nullable=False, unique=True
    )
    flow_type: Mapped[str] = mapped_column(String, nullable=False, unique=True)
