from datetime import date

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
)
from sqlalchemy.orm import declarative_base

Base = declarative_base()
base_metadata = Base.metadata


class PGClient(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "client"

    id = Column(Integer, primary_key=True, nullable=False, unique=True)
    phone = Column(
        Integer,
        CheckConstraint("CHAR_LENGTH(phone::TEXT) = 11", name="char_length_11"),
        CheckConstraint("LEFT(phone::text, 1) = '7'", name="first_digit_7"),
        nullable=False,
        unique=True,
    )
    age = Column(
        Integer,
        CheckConstraint("age > 0 AND age < 120", name="age_between_1_and_119"),
        nullable=False,
    )
    monthly_income = Column(
        Integer,
        CheckConstraint("monthly_income >= 0", name="monthly_income_positive"),
        nullable=False,
    )
    employment_type_id = Column(
        Integer, ForeignKey("employment_type.id"), nullable=False
    )
    has_property = Column(Boolean, nullable=False)


class PGEmploymentType(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "employment_type"

    id = Column(Integer, primary_key=True, nullable=False, unique=True)
    employment_type = Column(String, nullable=False, unique=True)


class PGHistory(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "history"

    loan_id = Column(String, primary_key=True, nullable=False, unique=True)
    owner_id = Column(Integer, ForeignKey("client.id"), nullable=False)
    product_name = Column(String, nullable=False, unique=True)
    amount = Column(
        Integer, CheckConstraint("amount > 0", name="amount_positive"), nullable=False
    )
    issue_date = Column(DateTime, nullable=False)
    term_days = Column(Integer, nullable=False)
    status = Column(Boolean, nullable=False)
    close_date = Column(DateTime, nullable=True)


class PGProduct(Base):  # type: ignore [valid-type, misc]
    __tablename__ = "product"

    id = Column(Integer, primary_key=True, nullable=False, unique=True)
    name = Column(String, nullable=False, unique=True)
    max_amount = Column(
        Integer,
        CheckConstraint("max_amount > 0", name="max_amount_positive"),
        nullable=False,
    )
    term_days = Column(
        Integer,
        CheckConstraint("term_days > 0", name="term_days_positive"),
        nullable=False,
    )
    interest_rate_daily = Column(Float, nullable=False)


class Client:
    def __init__(
        self,
        id: int,
        phone: str,
        age: int,
        monthly_income: int,
        employment_type: str,
        has_property: bool,
    ):
        self.id = id
        self.phone = phone
        self.age = age
        self.monthly_income = monthly_income
        self.employment_type = employment_type
        self.has_property = has_property


class Product:
    def __init__(
        self,
        id: int,
        name: str,
        max_amount: int,
        term_days: int,
        interest_rate_daily: float,
    ):
        self.id = id
        self.name = name
        self.max_amount = max_amount
        self.term_days = term_days
        self.interest_rate_daily = interest_rate_daily


class History:
    def __init__(
        self,
        loan_id: str,
        owner_id: int,
        product_name: str,
        amount: int,
        issue_date: date,
        term_days: int,
        status: bool,
        close_date: date | None,
    ):
        self.loan_id = loan_id
        self.owner_id = owner_id
        self.product_name = product_name
        self.amount = amount
        self.issue_date = issue_date
        self.term_days = term_days
        self.status = status
        self.close_date = close_date
