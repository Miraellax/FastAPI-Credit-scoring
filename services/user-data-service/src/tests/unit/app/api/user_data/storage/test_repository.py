import pytest
from datetime import date
from sqlalchemy.exc import IntegrityError

from src.app.api.user_data.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import ProductStatuses
from src.app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.user_data.storage.repository.sqlalchemy_repository import (
    SQLAlchemyHistoryRepository,
    SQLAlchemyProfileRepository,
)
from src.app.api.user_data.storage.repository import (
    get_profile_repository,
    get_history_repository,
)
from src.app.api.user_data.domain.schema import EmploymentType


@pytest.mark.asyncio
async def test_get_client_data_by_number_successful(
    create_and_delete_database, get_mock_db
):
    mock_repository = SQLAlchemyProfileRepository(db=get_mock_db)
    phone_number = PhoneNumberSchema(root="70000000001")

    result = await mock_repository.get_profile_data_by_phone(phone=phone_number.root)

    assert isinstance(result, UserDataSchema)


@pytest.mark.asyncio
async def test_get_client_data_by_number_not_found(
    create_and_delete_database, get_mock_db
):
    mock_repository = SQLAlchemyProfileRepository(db=get_mock_db)
    phone_number = PhoneNumberSchema(root="71111111111")

    result = await mock_repository.get_profile_data_by_phone(phone=phone_number.root)

    assert result is None


@pytest.mark.asyncio
async def test_post_client_successful(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyProfileRepository(db=get_mock_db)
    new_profile = UserDataCreateSchema(
        phone=PhoneNumberSchema(root="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    result = await mock_repository.post_profile(profile=new_profile)

    assert isinstance(result, UserDataSchema)


@pytest.mark.asyncio
async def test_post_client_duplicate_phone_number(
    create_and_delete_database, get_mock_db
):
    mock_repository = SQLAlchemyProfileRepository(db=get_mock_db)
    new_client = UserDataCreateSchema(
        phone=PhoneNumberSchema(root="70123456786"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    with pytest.raises(KeyError):
        await mock_repository.post_profile(profile=new_client)
        await mock_repository.post_profile(profile=new_client)


@pytest.mark.asyncio
async def test_post_history_successful(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    new_history = HistoryCreateSchema(
        loan_id="loan_70000000000_20260929000000",
        owner_id=1,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 29),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
    )
    result = await mock_repository.post_history(history=new_history)

    assert isinstance(result, HistorySchema)


@pytest.mark.asyncio
async def test_post_history_duplicate_loan_id(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    new_history = HistoryCreateSchema(
        loan_id="loan_70000000000_20260929000001",
        owner_id=1,
        product_name="PrimeCredit",
        amount=150000,
        issue_date=date(2026, 9, 29),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
    )
    with pytest.raises(KeyError):
        await mock_repository.post_history(history=new_history)
        await mock_repository.post_history(history=new_history)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "owner_id, expected",
    (pytest.param(-1, 0, id="successful_0"),),
)
async def test_get_history_by_owner_id(
    owner_id, expected, create_and_delete_database, get_mock_db
):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    result = await mock_repository.get_history_by_owner_id(profile_id=owner_id)

    assert len(result) == expected


@pytest.mark.asyncio
async def test_get_history_by_id_successful(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    loan_id = "loan_70000000001_20260927000000"

    result = await mock_repository.get_history_by_id(loan_id=loan_id)

    assert isinstance(result, HistorySchema)


@pytest.mark.asyncio
async def test_get_history_by_id_not_found(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    loan_id = "loan_not_found"

    result = await mock_repository.get_history_by_id(loan_id=loan_id)

    assert result is None


@pytest.mark.asyncio
async def test_update_client_successful(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyProfileRepository(db=get_mock_db)
    new_client = UserDataSchema(
        id=0,
        phone=PhoneNumberSchema(root="70000000002"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    result = await mock_repository.update_profile(profile=new_client)

    assert isinstance(result, UserDataSchema)


@pytest.mark.asyncio
async def test_update_client_not_found(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyProfileRepository(db=get_mock_db)
    new_client = UserDataSchema(
        id=-1,
        phone=PhoneNumberSchema(root="78880000000"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    with pytest.raises(KeyError):
        await mock_repository.update_profile(profile=new_client)


@pytest.mark.asyncio
async def test_update_history_close_successful(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    loan_id = "loan_70000000001_20260927000000"
    close_date = date(2027, 9, 27)

    result = await mock_repository.update_history_set_status_to_closed(
        loan_id=loan_id, close_date=close_date
    )

    assert isinstance(result, HistorySchema)


@pytest.mark.asyncio
async def test_update_history_close_not_found(create_and_delete_database, get_mock_db):
    mock_repository = SQLAlchemyHistoryRepository(db=get_mock_db)
    loan_id = "loan_not_found"
    close_date = date(2027, 9, 27)

    with pytest.raises(KeyError):
        await mock_repository.update_history_set_status_to_closed(
            loan_id=loan_id, close_date=close_date
        )
