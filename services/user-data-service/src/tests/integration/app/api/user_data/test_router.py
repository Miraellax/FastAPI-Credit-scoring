import pytest
from fastapi import status


# GET /api/user-data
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
            "70000000000",
            status.HTTP_200_OK,
            id="successful",
        ),
    ),
)
def test_get_user_data(test_client, phone_number, expected):
    response = test_client.get(f"/api/user-data?phone={phone_number}")

    assert response.status_code == expected


# PUT /api/user-data
# Сценарий 1 - создание (200) / обновление профиля (201)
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
def test_put_user_data_create_profile(test_client, phone_number, expected):
    body = {
        "phone": {"phone_number": phone_number},
        "profile": {
            "age": 30,
            "monthly_income": 50000,
            "employment_type": "Full_time",
            "has_property": True,
        },
    }

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == expected


def test_put_user_data_update_profile_successful(test_client):
    body = {
        "phone": {"phone_number": "70000000000"},
        "profile": {
            "age": 30,
            "monthly_income": 50000,
            "employment_type": "Full_time",
            "has_property": True,
        },
    }

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_200_OK


# Сценарий 2 - Добавление новой записи в историю (201) / пользователя нет (404)
def test_put_user_data_create_history_not_found(test_client):
    body = {
        "phone": {"phone_number": "79000000000"},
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

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_404_NOT_FOUND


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
def test_put_user_data_create_history(
    test_client, issue_date, close_date, status, expected
):
    body = {
        "phone": {"phone_number": "70000000000"},
        "loan_entry": {
            "loan_id": "loan_79000000000_20261012000000",
            "status": status,
            "close_date": close_date,
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": issue_date,
            "term_days": 120,
        },
    }

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == expected


# Сценарий 3 - Обновление статуса существующего займа (200)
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
            "2026-10-12",
            "2026-11-12",
            "closed",
            status.HTTP_200_OK,
            id="successful",
        ),
    ),
)
def test_put_user_data_update_history(
    test_client, issue_date, close_date, status, expected
):
    body = {
        "phone": {"phone_number": "79123456789"},
        "loan_entry": {
            "loan_id": "loan_79123456789_20260927000000",
            "status": status,
            "close_date": close_date,
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": issue_date,
            "term_days": 120,
        },
    }

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == expected


# Сценарий 4 - Комбинированное обновление:
#    создание профиля + создание истории (201) /
#    обновление профиля + создание истории (201) /
#    обновление профиля + обновление истории (200)
def test_put_user_data_create_profile_and_history_successful(test_client):
    body = {
        "phone": {"phone_number": "79800000000"},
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

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_201_CREATED


def test_put_user_data_update_profile_update_history_successful(test_client):
    body = {
        "phone": {"phone_number": "70000000000"},
        "profile": {
            "age": 60,
            "monthly_income": 500,
            "employment_type": "Full_time",
            "has_property": True,
        },
        "loan_entry": {
            "loan_id": "loan_70000000000_20260930000000",
            "status": "closed",
            "close_date": "2027-10-12",
            "owner_id": -1,
            "product_name": "PrimeCredit",
            "amount": 6700,
            "issue_date": "2026-09-30",
            "term_days": 120,
        },
    }

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_200_OK


def test_put_user_data_update_profile_create_history_successful(test_client):
    body = {
        "phone": {"phone_number": "79123456789"},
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

    response = test_client.put("/api/user-data", json=body)

    assert response.status_code == status.HTTP_201_CREATED
