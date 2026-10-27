import pytest
from datetime import date

from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.schema import UserDataBase as UserDataBaseSchema
from app.api.scoring.schema import History as HistorySchema
from app.api.scoring.schema import EmploymentType
from app.api.scoring.schema import ProductStatuses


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


def test_user_data_age_validation_negative_error():
    with pytest.raises(ValueError):
        UserDataBaseSchema(
            phone=PhoneNumberSchema(phone_number="70123456789"),
            age=-1,
            monthly_income=10000,
            employment_type=EmploymentType.FREELANCE,
            has_property=True,
        )


def test_user_data_age_validation_succesful():
    UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=1,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )


def test_history_validation_succesful():
    HistorySchema(
        id=0,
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
def test_history_validation(issue_date, close_date, status, expected):
    with pytest.raises(expected):
        HistorySchema(
            id=0,
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=issue_date,
            term_days=120,
            status=status,
            close_date=close_date,
        )
