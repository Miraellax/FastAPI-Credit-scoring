import pytest
from datetime import date

from src.app.api.user_data.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import ProductStatuses
from src.app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.user_data.storage.repository.sqlalchemy_repository import (
    SQLAlchemyHistoryRepository,
    SQLAlchemyClientRepository,
)
from src.app.api.user_data.storage.repository import (
    get_client_repository,
    get_history_repository,
)
from src.app.api.user_data.domain.schema import EmploymentType


def test_get_client_data_by_number_successful(mock_client_db):
    mock_repository = SQLAlchemyClientRepository(db=mock_client_db)
    phone_number = PhoneNumberSchema(phone_number="70000000001")

    result = mock_repository.get_client_data_by_phone(phone=phone_number.phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_client_data_by_number_not_found(mock_client_db):
    mock_repository = SQLAlchemyClientRepository(db=mock_client_db)
    phone_number = PhoneNumberSchema(phone_number="71111111111")

    result = mock_repository.get_client_data_by_phone(phone=phone_number.phone_number)

    assert result is None


def test_post_client_successful(mock_client_db):
    mock_repository = SQLAlchemyClientRepository(db=mock_client_db)
    new_client = UserDataCreateSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    result = mock_repository.post_client(client=new_client)

    assert isinstance(result, UserDataSchema)


def test_post_client_duplicate_phone_number(mock_client_db):
    mock_repository = SQLAlchemyClientRepository(db=mock_client_db)
    new_client = UserDataCreateSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    with pytest.raises(KeyError):
        mock_repository.post_client(client=new_client)
        mock_repository.post_client(client=new_client)


def test_post_history_successful(mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    new_history = HistoryCreateSchema(
        loan_id="loan_70000000000_20260929000000",
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 29),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
    )
    result = mock_repository.post_history(history=new_history)

    assert isinstance(result, HistorySchema)


def test_post_history_duplicate_loan_id(mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    new_history = HistoryCreateSchema(
        loan_id="loan_70000000000_20260929000000",
        owner_id=0,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 29),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
    )
    with pytest.raises(KeyError):
        mock_repository.post_history(history=new_history)
        mock_repository.post_history(history=new_history)


@pytest.mark.parametrize(
    "owner_id, expected",
    (
        pytest.param(-1, 0, id="successful_0"),
        pytest.param(1, 1, id="successful_1"),
    ),
)
def test_get_history_by_owner_id(owner_id, expected, mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    result = mock_repository.get_history_by_owner_id(client_id=owner_id)

    assert len(result) == expected
    if len(result) != 0:
        assert isinstance(result[0], HistorySchema)


def test_get_history_by_id_successful(mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    loan_id = "loan_70000000000_20260927000000"

    result = mock_repository.get_history_by_id(loan_id=loan_id)

    assert isinstance(result, HistorySchema)


def test_get_history_by_id_not_found(mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    loan_id = "loan_not_found"

    result = mock_repository.get_history_by_id(loan_id=loan_id)

    assert result is None


def test_update_client_successful(mock_client_db):
    mock_repository = SQLAlchemyClientRepository(db=mock_client_db)
    new_client = UserDataSchema(
        id=0,
        phone=PhoneNumberSchema(phone_number="70000000000"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    result = mock_repository.update_client(client=new_client)

    assert isinstance(result, UserDataSchema)


def test_update_client_not_found(mock_client_db):
    mock_repository = SQLAlchemyClientRepository(db=mock_client_db)
    new_client = UserDataSchema(
        id=-1,
        phone=PhoneNumberSchema(phone_number="78800000000"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    with pytest.raises(Exception):
        mock_repository.update_client(client=new_client)


def test_update_history_close_successful(mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    loan_id = "loan_70000000000_20260927000000"
    close_date = date(2027, 9, 27)

    result = mock_repository.update_history_set_status_to_closed(
        loan_id=loan_id, close_date=close_date
    )

    assert isinstance(result, HistorySchema)


def test_update_history_close_not_found(mock_history_db):
    mock_repository = SQLAlchemyHistoryRepository(db=mock_history_db)
    loan_id = "loan_not_found"
    close_date = date(2027, 9, 27)

    with pytest.raises(KeyError):
        mock_repository.update_history_set_status_to_closed(
            loan_id=loan_id, close_date=close_date
        )
