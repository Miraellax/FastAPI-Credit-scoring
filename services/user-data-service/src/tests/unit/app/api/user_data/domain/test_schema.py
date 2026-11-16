import pytest
from datetime import date

from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserDataBase as UserDataBaseSchema
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import EmploymentType
from src.app.api.user_data.domain.schema import ProductStatuses


@pytest.mark.parametrize(
    "phone_number, expected",
    (
        pytest.param("7abo4567890", ValueError, id="not_all_digits"),
        pytest.param("7", ValueError, id="incorrect_length_below_11"),
        pytest.param("712345678901", ValueError, id="incorrect_length_above_11"),
        pytest.param("10000000000", ValueError, id="incorrect_first_digit"),
    ),
)
def test_phone_number_validation(phone_number, expected):
    with pytest.raises(expected):
        PhoneNumberSchema(phone_number=phone_number)


def test_phone_number_validation_correct():
    PhoneNumberSchema(phone_number="71234567890")


@pytest.mark.parametrize(
    "age, expected",
    (
        pytest.param(0, ValueError, id="zero"),
        pytest.param(-1, ValueError, id="negative"),
        pytest.param(120, ValueError, id="120"),
        pytest.param(121, ValueError, id="above_120"),
    ),
)
def test_user_data_age_validation_error(age, expected):
    with pytest.raises(expected):
        UserDataBaseSchema(
            phone=PhoneNumberSchema(phone_number="70123456789"),
            age=age,
            monthly_income=10000,
            employment_type=EmploymentType.FREELANCE,
            has_property=True,
        )


@pytest.mark.parametrize(
    "age",
    (
        pytest.param(1, id="1"),
        pytest.param(119, id="119"),
    ),
)
def test_user_data_age_validation_succesful(age):
    UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )


@pytest.mark.parametrize(
    "monthly_income, expected",
    (
        pytest.param(0, ValueError, id="zero"),
        pytest.param(-1, ValueError, id="negative"),
    ),
)
def test_user_data_monthly_income_validation_error(monthly_income, expected):
    with pytest.raises(expected):
        UserDataBaseSchema(
            phone=PhoneNumberSchema(phone_number="70123456789"),
            age=18,
            monthly_income=monthly_income,
            employment_type=EmploymentType.FREELANCE,
            has_property=True,
        )


def test_user_data_monthly_income_validation_successful():
    UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=1,
        monthly_income=1,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )


def test_history_validation_succesful():
    HistorySchema(
        loan_id="loan_70000000000_20260927000000",
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 27),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
    )


@pytest.mark.parametrize(
    "issue_date, close_date, status, expected",
    (
        pytest.param(
            date(2026, 9, 27),
            None,
            ProductStatuses.CLOSED,
            ValueError,
            id="closed_status_no_close_date",
        ),
        pytest.param(
            date(2026, 9, 27),
            date(2025, 9, 27),
            ProductStatuses.CLOSED,
            ValueError,
            id="closed_status_but_earlier_than_opened",
        ),
        pytest.param(
            date(2026, 9, 27),
            date(2026, 9, 27),
            ProductStatuses.OPEN,
            ValueError,
            id="opened_status_but_has_close_date",
        ),
    ),
)
def test_history_date_validation(issue_date, close_date, status, expected):
    with pytest.raises(expected):
        HistorySchema(
            loan_id="loan_70000000000_20260927000000",
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=issue_date,
            term_days=120,
            status=status,
            close_date=close_date,
        )


def test_history_term_days_validation_successful():
    HistorySchema(
        loan_id="loan_70000000000_20260927000000",
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 27),
        term_days=1,
        status=ProductStatuses.OPEN,
        close_date=None,
    )


@pytest.mark.parametrize(
    "term_days, expected",
    (
        pytest.param(-1, ValueError, id="negative"),
        pytest.param(0, ValueError, id="zero"),
    ),
)
def test_history_term_days_validation_error(term_days, expected):
    with pytest.raises(expected):
        HistorySchema(
            loan_id="loan_70000000000_20260927000000",
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 27),
            term_days=term_days,
            status=ProductStatuses.OPEN,
            close_date=None,
        )


def test_history_amount_validation_successful():
    HistorySchema(
        loan_id="loan_70000000000_20260927000000",
        owner_id=0,
        product_name="PrimeCredit",
        amount=1,
        issue_date=date(2026, 9, 27),
        term_days=1,
        status=ProductStatuses.OPEN,
        close_date=None,
    )


@pytest.mark.parametrize(
    "amount, expected",
    (
        pytest.param(-1, ValueError, id="negative"),
        pytest.param(0, ValueError, id="zero"),
    ),
)
def test_history_amount_validation_error(amount, expected):
    with pytest.raises(expected):
        HistorySchema(
            loan_id="loan_70000000000_20260927000000",
            owner_id=0,
            product_name="PrimeCredit",
            amount=amount,
            issue_date=date(2026, 9, 27),
            term_days=120,
            status=ProductStatuses.OPEN,
            close_date=None,
        )
