import pytest
from fastapi import status

from app.api.scoring.service import ScoringDecisionType


@pytest.mark.parametrize(
    "user_data, expected_product_name",
    (
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 18,
                "monthly_income": 10000,
                "employment_type": "Full_time",
                "has_property": False,
            },
            "MicroLoan",
            id="microloan",
        ),
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 30,
                "monthly_income": 30000,
                "employment_type": "Full_time",
                "has_property": False,
            },
            "QuickMoney",
            id="quickmoney",
        ),
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 28,
                "monthly_income": 45000,
                "employment_type": "Full_time",
                "has_property": True,
            },
            "ConsumerLoan",
            id="consumerloan",
        ),
    ),
)
def test_post_get_pioneer_client_scoring_successful(
    test_client, user_data, expected_product_name
):
    body = {
        "user_data": user_data,
        "products": [
            {
                "name": "MicroLoan",
                "max_amount": 3000000,
                "term_days": 30,
                "interest_rate_daily": 2.0,
                "id": 0,
            },
            {
                "name": "QuickMoney",
                "max_amount": 1500000,
                "term_days": 15,
                "interest_rate_daily": 2.5,
                "id": 1,
            },
            {
                "name": "ConsumerLoan",
                "max_amount": 50000000,
                "term_days": 90,
                "interest_rate_daily": 1.5,
                "id": 2,
            },
        ],
    }

    response = test_client.post("/api/scoring/pioneer", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["decision"] == ScoringDecisionType.ACCEPTED.value
    assert response.json()["product"]["name"] == expected_product_name


@pytest.mark.parametrize(
    "user_data",
    (
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 18,
                "monthly_income": 10000,
                "employment_type": "Full_time",
                "has_property": False,
            },
            id="microloan",
        ),
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 30,
                "monthly_income": 30000,
                "employment_type": "Full_time",
                "has_property": False,
            },
            id="quickmoney",
        ),
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 28,
                "monthly_income": 45000,
                "employment_type": "Full_time",
                "has_property": True,
            },
            id="consumerloan",
        ),
    ),
)
def test_post_get_pioneer_client_scoring_empty_products(test_client, user_data):
    body = {"user_data": user_data, "products": []}

    response = test_client.post("/api/scoring/pioneer", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["decision"] == ScoringDecisionType.REJECTED.value
    assert response.json()["product"] is None


@pytest.mark.parametrize(
    "user_data",
    (
        pytest.param(
            {
                "phone": {"phone_number": "aboba"},
                "age": 18,
                "monthly_income": 10000,
                "employment_type": "Full_time",
                "has_property": False,
            },
            id="phone_number",
        ),
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": -5,
                "monthly_income": 30000,
                "employment_type": "Full_time",
                "has_property": False,
            },
            id="age",
        ),
        pytest.param(
            {
                "phone": {"phone_number": "79123456789"},
                "age": 28,
                "monthly_income": 45000,
                "employment_type": "unknown",
                "has_property": True,
            },
            id="employment_type",
        ),
    ),
)
def test_post_get_pioneer_client_scoring_unprocessable_content(test_client, user_data):
    body = {"user_data": user_data, "products": []}

    response = test_client.post("/api/scoring/pioneer", json=body)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
