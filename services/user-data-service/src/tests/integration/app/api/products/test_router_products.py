import pytest
from src.app.service import app
from src.app.database import get_db


# GET /api/products
@pytest.mark.asyncio
@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(
            "Pioneer",
            3,
            id="pioneer",
        ),
        pytest.param(
            "Repeater",
            3,
            id="repeater",
        ),
    ),
)
async def test_get_products_successful(
    async_test_client, flow_type, expected, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    response = await async_test_client.get(f"/api/products?flow_type={flow_type}")

    assert response.status_code == 200
    assert len(response.json()["products"]) == expected


@pytest.mark.asyncio
async def test_get_products_unknown_flow_type(
    async_test_client, create_and_delete_database, get_mock_db
):
    app.dependency_overrides[get_db] = lambda: get_mock_db

    response = await async_test_client.get(f"/api/products?flow_type=unknown")

    assert response.status_code == 422
