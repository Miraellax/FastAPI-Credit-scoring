import pytest
from datetime import date

from app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from app.api.user_data.domain.schema import UserData as UserDataSchema
from app.api.user_data.domain.schema import UserDataEditable as UserDataEditableSchema
from app.api.user_data.domain.schema import History as HistorySchema
from app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from app.api.user_data.domain.schema import EmploymentType, ProductStatuses
from app.api.user_data.storage.models import Product as ProductModel
from app.api.user_data.storage.models import History as HistoryModel
from app.api.user_data.domain.service import (
    get_get_client_by_phone,
    get_get_client_history,
    get_create_or_update_history_data,
    get_create_profile_and_history,
    post_history_data,
    post_profile_data,
    update_loan_set_status_to_closed,
    get_update_profile_data_by_phone,
)


def test_get_get_client_by_number_successful(mock_client_db):
    phone_number = PhoneNumberSchema(phone_number="70000000000")
    get_client_number = get_get_client_by_phone(mock_client_db)

    result = get_client_number(phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_get_client_by_number_not_found(mock_client_db):
    phone_number = PhoneNumberSchema(phone_number="79900000000")
    get_client_number = get_get_client_by_phone(mock_client_db)

    result = get_client_number(phone_number)

    assert result is None


@pytest.mark.parametrize(
    "client_id, expected",
    (
        pytest.param(0, 1, id="successful"),
        pytest.param(3, 0, id="not_found"),
    ),
)
def test_get_get_client_history(mock_history_db, client_id, expected):
    get_client_history = get_get_client_history(mock_history_db)

    result = get_client_history(client_id)

    assert len(result) == expected
    if expected > 0:
        assert isinstance(result[0], HistorySchema)



def test_post_profile_data_successful(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")

    result = post_profile_data(mock_client_db, client, phone_number)

    assert isinstance(result, UserDataSchema)


def test_post_profile_data_duplicate_phone_number(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")

    with pytest.raises(KeyError):
        post_profile_data(mock_client_db, client, phone_number)
        post_profile_data(mock_client_db, client, phone_number)


def test_post_history_data_successful(mock_history_db):
    history = HistorySchema(
        product_name="PrimeCredit",
        amount=1000,
        issue_date=date(2026, 10, 10),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
        loan_id="loan_70000000000_20261010000000",
        owner_id=0,
    )
    owner_id = 0

    result = post_history_data(mock_history_db, owner_id, history)

    assert isinstance(result, HistorySchema)


def test_post_history_data_duplicate_loan_id(mock_history_db):
    history = HistorySchema(
        product_name="PrimeCredit",
        amount=1000,
        issue_date=date(2026, 10, 10),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
        loan_id="loan_70000000000_20261010000000",
        owner_id=0,
    )
    owner_id = 0
    with pytest.raises(KeyError):
        post_history_data(mock_history_db, owner_id, history)
        post_history_data(mock_history_db, owner_id, history)


def test_get_update_profile_data_by_phone_successful(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="70000000000")
    update_profile_data_by_phone = get_update_profile_data_by_phone(
        mock_client_db
    )

    result = update_profile_data_by_phone(client, phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_update_profile_data_by_phone_not_found(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="79000000000")
    update_profile_data_by_phone = get_update_profile_data_by_phone(
        mock_client_db
    )

    with pytest.raises(KeyError):
        update_profile_data_by_phone(client, phone_number)


def test_update_loan_set_status_to_closed_successful(mock_history_db):
    close_date = date(2027, 9, 10)
    loan_id = "loan_70000000000_20260927000000"

    result = update_loan_set_status_to_closed(mock_history_db, loan_id, close_date)

    assert isinstance(result, HistorySchema)


def test_update_loan_set_status_to_closed_not_found(mock_history_db):
    close_date = date(2027, 9, 10)
    loan_id = "loan_not_found"

    with pytest.raises(KeyError):
        update_loan_set_status_to_closed(mock_history_db, loan_id, close_date)
