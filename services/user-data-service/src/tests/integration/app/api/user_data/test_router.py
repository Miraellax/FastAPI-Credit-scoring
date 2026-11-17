import pytest
from fastapi import status
from datetime import date
from src.app.service import app
from src.app.database import get_db


# GET /api/user-data
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "phone_number, expected",
    (
        pytest.param(
            "aboba",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            id="error_unprocessable_phone_number",
        ),
        pytest.param(
            "79999999999",
            status.HTTP_404_NOT_FOUND,
            id="error_client_not_found",
        ),
        pytest.param(
            "70000000001",
            status.HTTP_200_OK,
            id="successful",
        ),
    ),
)
async def test_get_user_data(
    async_test_client, phone_number, expected, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    response = await async_test_client.get(f"/api/user-data?phone={phone_number}")

    assert response.status_code == expected


# PUT /api/user-data
# Сценарий 1 - создание (200) / обновление профиля (201)
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "phone_number, expected",
    (
        pytest.param(
            "aboba",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            id="error_unprocessable_phone_number",
        ),
        pytest.param(
            "71000000000",
            status.HTTP_201_CREATED,
            id="successful",
        ),
    ),
)
async def test_put_user_data_create_profile(
    async_test_client, create_and_delete_database, get_mock_db, phone_number, expected
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": phone_number,
        "profile": {
            "age": 30,
            "monthly_income": 50000,
            "employment_type": "Full_time",
            "has_property": True,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == expected


@pytest.mark.asyncio
async def test_put_user_data_update_profile_successful(
    async_test_client, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "70000000001",
        "profile": {
            "age": 30,
            "monthly_income": 50000,
            "employment_type": "Full_time",
            "has_property": True,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_200_OK


# Сценарий 2 - Добавление новой записи в историю (201) / пользователя нет (404)
@pytest.mark.asyncio
async def test_put_user_data_create_history_not_found(
    async_test_client, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "79000000000",
        "loan_entry": {
            "loan_id": "loan_79000000000_20261012000000",
            "status": "open",
            "close_date": None,
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": "2026-10-12",
            "term_days": 120,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "issue_date, close_date, status, expected",
    (
        pytest.param(
            "2026-09-27",
            None,
            "closed",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            id="error_closed_status_no_close_date",
        ),
        pytest.param(
            "2026-09-27",
            "2025-09-27",
            "closed",
            status.HTTP_400_BAD_REQUEST,
            id="error_closed_status_but_earlier_than_opened",
        ),
        pytest.param(
            "2026-09-27",
            "2026-09-27",
            "open",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            id="error_opened_status_but_has_close_date",
        ),
        pytest.param(
            "2026-10-12",
            None,
            "open",
            status.HTTP_201_CREATED,
            id="successful",
        ),
    ),
)
async def test_put_user_data_create_history_error(
    async_test_client,
    issue_date,
    close_date,
    status,
    expected,
    create_and_delete_database,
    get_mock_db,
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "70000000001",
        "loan_entry": {
            "loan_id": "loan_79000000001_20261012000000",
            "status": status,
            "close_date": close_date,
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": issue_date,
            "term_days": 120,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == expected


# Сценарий 3 - Обновление статуса существующего займа (200)
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "issue_date, close_date, status, expected",
    (
        pytest.param(
            "2026-10-12",
            "2026-11-12",
            "closed",
            status.HTTP_200_OK,
            id="successful",
        ),
        pytest.param(
            "2026-09-27",
            None,
            "closed",
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            id="error_closed_status_no_close_date",
        ),
        pytest.param(
            "2026-09-27",
            "2025-09-27",
            "closed",
            status.HTTP_400_BAD_REQUEST,
            id="error_closed_status_but_earlier_than_opened",
        ),
    ),
)
async def test_put_user_data_update_history(
    async_test_client,
    create_and_delete_database,
    get_mock_db,
    issue_date,
    close_date,
    status,
    expected,
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "70000000002",
        "loan_entry": {
            "loan_id": "loan_70000000002_20261027000000",
            "status": status,
            "close_date": close_date,
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": issue_date,
            "term_days": 120,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == expected


# Сценарий 4 - Комбинированное обновление:
#    создание профиля + создание истории (201) /
#    обновление профиля + создание истории (201) /
#    обновление профиля + обновление истории (200)
@pytest.mark.asyncio
async def test_put_user_data_create_profile_and_history_successful(
    async_test_client, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "79000000000",
        "profile": {
            "age": 30,
            "monthly_income": 50000,
            "employment_type": "Full_time",
            "has_property": True,
        },
        "loan_entry": {
            "loan_id": "loan_79800000000_20261012000000",
            "status": "closed",
            "close_date": "2027-10-12",
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": "2026-10-12",
            "term_days": 120,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.asyncio
async def test_put_user_data_update_profile_update_history_successful(
    async_test_client, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "70000000001",
        "profile": {
            "age": 60,
            "monthly_income": 500,
            "employment_type": "Full_time",
            "has_property": True,
        },
        "loan_entry": {
            "loan_id": "loan_70000000001_20261027000000",
            "status": "closed",
            "close_date": "2027-10-12",
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": "2026-10-27",
            "term_days": 120,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.asyncio
async def test_put_user_data_update_profile_create_history_successful(
    async_test_client, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    body = {
        "phone": "79123456789",
        "profile": {
            "age": 60,
            "monthly_income": 500,
            "employment_type": "Full_time",
            "has_property": True,
        },
        "loan_entry": {
            "loan_id": "loan_79123456789_20260930000000",
            "status": "open",
            "close_date": None,
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": "2026-09-30",
            "term_days": 120,
        },
    }

    response = await async_test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_201_CREATED
