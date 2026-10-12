import pytest
from datetime import date

from app.api.user_data.schema import PhoneNumber as PhoneNumberSchema
from app.api.user_data.schema import UserData as UserDataSchema
from app.api.user_data.schema import UserDataEditable as UserDataEditableSchema
from app.api.user_data.schema import History as HistorySchema
from app.api.user_data.schema import HistoryCreate as HistoryCreateSchema
from app.api.user_data.schema import EmploymentType, ProductStatuses
from app.api.user_data.models import Product as ProductModel
from app.api.user_data.models import History as HistoryModel
from app.api.user_data.service import (
    get_get_client_by_number,
    get_get_client_history,
    get_get_history_by_loan_id,
    get_post_history_data,
    get_post_profile_data,
    get_update_loan_close_date,
    get_update_profile_data_by_phone_number,
)


def test_get_get_client_by_number_successful(mock_client_db):
    phone_number = PhoneNumberSchema(phone_number="70000000000")
    get_client_number = get_get_client_by_number(mock_client_db)

    result = get_client_number(phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_get_client_by_number_not_found(mock_client_db):
    phone_number = PhoneNumberSchema(phone_number="79900000000")
    get_client_number = get_get_client_by_number(mock_client_db)

    result = get_client_number(phone_number)

    assert result is None


def test_get_get_client_history_successful(mock_history_db):
    client_id = 0
    get_client_history = get_get_client_history(mock_history_db)

    result = get_client_history(client_id)

    assert isinstance(result[0], HistorySchema)
    assert len(result) == 1


def test_get_get_client_history_not_found(mock_history_db):
    client_id = 3
    get_client_history = get_get_client_history(mock_history_db)

    result = get_client_history(client_id)

    assert len(result) == 0


def test_get_get_history_by_loan_id_successful(mock_history_db):
    loan_id = "loan_70000000000_20260927000000"
    get_history_by_loan_id = get_get_history_by_loan_id(mock_history_db)

    result = get_history_by_loan_id(loan_id)

    assert isinstance(result, HistorySchema)


def test_get_get_history_by_loan_id_not_found(mock_history_db):
    loan_id = "loan_not_found"
    get_history_by_loan_id = get_get_history_by_loan_id(mock_history_db)

    result = get_history_by_loan_id(loan_id)

    assert result is None


def test_get_post_profile_data_successful(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")
    post_profile_data = get_post_profile_data(mock_client_db)

    result = post_profile_data(client, phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_post_profile_data_duplicate_phone_number(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")
    post_profile_data = get_post_profile_data(mock_client_db)

    with pytest.raises(KeyError):
        post_profile_data(client, phone_number)
        post_profile_data(client, phone_number)


def test_get_post_history_data_successful(mock_history_db):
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
    post_history_data = get_post_history_data(mock_history_db)

    result = post_history_data(owner_id, history)

    assert isinstance(result, HistorySchema)


def test_get_post_history_data_duplicate_loan_id(mock_history_db):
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
    post_history_data = get_post_history_data(mock_history_db)

    with pytest.raises(KeyError):
        post_history_data(owner_id, history)
        post_history_data(owner_id, history)


def test_get_update_profile_data_by_phone_number_successful(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="70000000000")
    update_profile_data_by_phone_number = get_update_profile_data_by_phone_number(
        mock_client_db
    )

    result = update_profile_data_by_phone_number(client, phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_update_profile_data_by_phone_number_not_found(mock_client_db):
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="79000000000")
    update_profile_data_by_phone_number = get_update_profile_data_by_phone_number(
        mock_client_db
    )

    with pytest.raises(KeyError):
        update_profile_data_by_phone_number(client, phone_number)


def test_get_update_loan_close_date_successful(mock_history_db):
    close_date = date(2027, 9, 10)
    loan_id = "loan_70000000000_20260927000000"
    update_loan_close_date = get_update_loan_close_date(mock_history_db)

    result = update_loan_close_date(loan_id, close_date)

    assert isinstance(result, HistorySchema)


def test_get_update_loan_close_date_not_found(mock_history_db):
    close_date = date(2027, 9, 10)
    loan_id = "loan_not_found"
    update_loan_close_date = get_update_loan_close_date(mock_history_db)

    with pytest.raises(KeyError):
        update_loan_close_date(loan_id, close_date)
