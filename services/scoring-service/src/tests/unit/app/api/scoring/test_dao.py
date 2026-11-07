import pytest
from datetime import date

from app.api.scoring.schema import UserDataCreate as UserDataCreateSchema
from app.api.scoring.schema import UserData as UserDataSchema
from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.schema import History as HistorySchema
from app.api.scoring.schema import ProductStatuses
from app.api.scoring.schema import HistoryCreate as HistoryCreateSchema
from app.api.scoring.dao import (
    post_client,
    post_history,
    get_client_data_by_phone,
    get_history_by_owner_id,
)
from app.api.scoring.schema import EmploymentType


def test_post_client_successful(mock_pioneer_client_db):
    new_client = UserDataCreateSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    result = post_client(db=mock_pioneer_client_db, client=new_client)

    assert isinstance(result, UserDataSchema)


def test_get_client_data_by_phone_successful(mock_repeater_client_db):
    phone_number = PhoneNumberSchema(phone_number="70000000001")

    result = get_client_data_by_phone(
        db=mock_repeater_client_db, phone=phone_number.phone_number
    )

    assert isinstance(result, UserDataSchema)


def test_get_client_data_by_phone_not_found(mock_repeater_client_db):
    phone_number = PhoneNumberSchema(phone_number="71111111111")

    result = get_client_data_by_phone(
        db=mock_repeater_client_db, phone=phone_number.phone_number
    )

    assert result is None


def test_post_history_successful(mock_history_db):
    new_history = HistoryCreateSchema(
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 27),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
    )
    result = post_history(db=mock_history_db, history=new_history)

    assert isinstance(result, HistorySchema)


@pytest.mark.parametrize(
    "owner_id, expected",
    (
        pytest.param(-1, 0, id="successful_0"),
        pytest.param(1, 1, id="successful_1"),
    ),
)
def test_get_history_by_owner_id(owner_id, expected, mock_history_db):
    result = get_history_by_owner_id(db=mock_history_db, client_id=owner_id)

    assert len(result) == expected
    if len(result) != 0:
        assert isinstance(result[0], HistorySchema)
