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
import app.api.user_data.service as app_service

@pytest.mark.asyncio
async def test_get_get_client_by_number_successful(monkeypatch):
    async def mock_get_client_data_by_number(*args, **kwargs):
        return UserDataSchema(
            id=1,
            age=10,
            monthly_income=100,
            employment_type=EmploymentType("Freelance"),
            has_property=True,
            phone=PhoneNumberSchema(phone_number="70000000000")
        )
    monkeypatch.setattr(app_service, "get_client_data_by_number", mock_get_client_data_by_number)

    phone_number = PhoneNumberSchema(phone_number="70000000000")
    get_client_number = get_get_client_by_number(None)

    result = await get_client_number(phone_number)

    assert isinstance(result, UserDataSchema)


@pytest.mark.asyncio
async def test_get_get_client_by_number_not_found(monkeypatch):
    async def mock_get_client_data_by_number(*args, **kwargs):
        return None
    monkeypatch.setattr(app_service, "get_client_data_by_number", mock_get_client_data_by_number)

    phone_number = PhoneNumberSchema(phone_number="70000000000")
    get_client_number = get_get_client_by_number(None)

    result = await get_client_number(phone_number)

    assert result is None


@pytest.mark.asyncio
async def test_get_get_client_history_successful(monkeypatch):
    async def mock_get_history_by_owner_id(*args, **kwargs):
        return [HistorySchema(
            loan_id="loan_0_0",
            status=ProductStatuses.OPEN,
            close_date=None,
            issue_date=date(2026, 10, 10),
            term_days=10,
            amount=1000,
            product_name="PrimeCredit",
            owner_id=0
        )]
    monkeypatch.setattr(app_service, "get_history_by_owner_id", mock_get_history_by_owner_id)

    client_id = 0
    get_client_history = get_get_client_history(None)

    result = await get_client_history(client_id)

    assert isinstance(result[0], HistorySchema)
    assert len(result) == 1


@pytest.mark.asyncio
async def test_get_get_client_history_not_found(monkeypatch):
    async def mock_get_history_by_owner_id(*args, **kwargs):
        return []
    monkeypatch.setattr(app_service, "get_history_by_owner_id", mock_get_history_by_owner_id)

    client_id = 3
    get_client_history = get_get_client_history(None)

    result = await get_client_history(client_id)

    assert len(result) == 0


@pytest.mark.asyncio
async def test_get_get_history_by_loan_id_successful(monkeypatch):
    async def mock_get_history_by_id(*args, **kwargs):
        return HistorySchema(
            loan_id="loan_0_0",
            status=ProductStatuses.OPEN,
            close_date=None,
            issue_date=date(2026, 10, 10),
            term_days=10,
            amount=1000,
            product_name="PrimeCredit",
            owner_id=0
        )
    monkeypatch.setattr(app_service, "get_history_by_id", mock_get_history_by_id)

    loan_id = "loan_70000000000_20260927000000"
    get_history_by_loan_id = get_get_history_by_loan_id(None)

    result = await get_history_by_loan_id(loan_id)

    assert isinstance(result, HistorySchema)


@pytest.mark.asyncio
async def test_get_get_history_by_loan_id_not_found(monkeypatch):
    async def mock_get_history_by_id(*args, **kwargs):
        return None
    monkeypatch.setattr(app_service, "get_history_by_id", mock_get_history_by_id)

    loan_id = "loan_not_found"
    get_history_by_loan_id = get_get_history_by_loan_id(None)

    result = await get_history_by_loan_id(loan_id)

    assert result is None


@pytest.mark.asyncio
async def test_get_post_profile_data_successful(monkeypatch):
    async def mock_post_client(*args, **kwargs):
        return UserDataSchema(
            id=1,
            age=20,
            monthly_income=1000,
            employment_type=EmploymentType("Freelance"),
            has_property=True,
            phone=PhoneNumberSchema(phone_number="71000000000")
        )
    monkeypatch.setattr(app_service, "post_client", mock_post_client)

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")
    post_profile_data = get_post_profile_data(None)

    result = await post_profile_data(client, phone_number)

    assert isinstance(result, UserDataSchema)


@pytest.mark.asyncio
async def test_get_post_profile_data_duplicate_phone_number(monkeypatch):
    async def mock_post_client(*args, **kwargs):
        raise KeyError
    monkeypatch.setattr(app_service, "post_client", mock_post_client)

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")
    post_profile_data = get_post_profile_data(None)

    with pytest.raises(KeyError):
        await post_profile_data(client, phone_number)
        await post_profile_data(client, phone_number)


@pytest.mark.asyncio
async def test_get_post_history_data_successful(monkeypatch):
    async def mock_post_history(*args, **kwargs):
        return HistorySchema(
            loan_id="loan_70000000000_20261010000000",
            status=ProductStatuses.OPEN,
            close_date=None,
            issue_date=date(2026, 10, 10),
            term_days=120,
            amount=1000,
            product_name="PrimeCredit",
            owner_id=0
        )
    monkeypatch.setattr(app_service, "post_history", mock_post_history)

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
    post_history_data = get_post_history_data(None)

    result = await post_history_data(owner_id, history)

    assert isinstance(result, HistorySchema)


@pytest.mark.asyncio
async def test_get_post_history_data_duplicate_loan_id(monkeypatch):
    async def mock_post_history(*args, **kwargs):
        raise KeyError
    monkeypatch.setattr(app_service, "post_history", mock_post_history)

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
    post_history_data = get_post_history_data(None)

    with pytest.raises(KeyError):
        await post_history_data(owner_id, history)
        await post_history_data(owner_id, history)


@pytest.mark.asyncio
async def test_get_update_profile_data_by_phone_number_successful(monkeypatch):
    async def mock_get_client_data_by_number(*args, **kwargs):
        return UserDataSchema(
            id=1,
            age=10,
            monthly_income=1000,
            employment_type=EmploymentType("Freelance"),
            has_property=True,
            phone=PhoneNumberSchema(phone_number="71000000000")
        )
    async def mock_update_client(*args, **kwargs):
        return UserDataSchema(
            id=1,
            age=20,
            monthly_income=1000,
            employment_type=EmploymentType("Freelance"),
            has_property=True,
            phone=PhoneNumberSchema(phone_number="71000000000")
        )
    monkeypatch.setattr(app_service, "get_client_data_by_number", mock_get_client_data_by_number)
    monkeypatch.setattr(app_service, "update_client", mock_update_client)

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="70000000000")
    update_profile_data_by_phone_number = get_update_profile_data_by_phone_number(None)

    result = await update_profile_data_by_phone_number(client, phone_number)

    assert isinstance(result, UserDataSchema)


@pytest.mark.asyncio
async def test_get_update_profile_data_by_phone_number_not_found(monkeypatch):
    async def mock_get_client_data_by_number(*args, **kwargs):
        return None
    async def mock_update_client(*args, **kwargs):
        return None
    monkeypatch.setattr(app_service, "get_client_data_by_number", mock_get_client_data_by_number)
    monkeypatch.setattr(app_service, "update_client", mock_update_client)
    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="79000000000")
    update_profile_data_by_phone_number = get_update_profile_data_by_phone_number(None)

    with pytest.raises(KeyError):
        await update_profile_data_by_phone_number(client, phone_number)


@pytest.mark.asyncio
async def test_get_update_loan_close_date_successful(monkeypatch):
    async def mock_update_history_close(*args, **kwargs):
        return HistorySchema(
            loan_id="loan_70000000000_20261010000000",
            status=ProductStatuses.OPEN,
            close_date=None,
            issue_date=date(2026, 10, 10),
            term_days=120,
            amount=1000,
            product_name="PrimeCredit",
            owner_id=0
        )
    monkeypatch.setattr(app_service, "update_history_close", mock_update_history_close)

    close_date = date(2027, 9, 10)
    loan_id = "loan_70000000000_20260927000000"
    update_loan_close_date = get_update_loan_close_date(None)

    result = await update_loan_close_date(loan_id, close_date)

    assert isinstance(result, HistorySchema)


@pytest.mark.asyncio
async def test_get_update_loan_close_date_not_found(monkeypatch):
    async def mock_update_history_close(*args, **kwargs):
        raise KeyError
    monkeypatch.setattr(app_service, "update_history_close", mock_update_history_close)

    close_date = date(2027, 9, 10)
    loan_id = "loan_not_found"
    update_loan_close_date = get_update_loan_close_date(monkeypatch)

    with pytest.raises(KeyError):
        await update_loan_close_date(loan_id, close_date)
