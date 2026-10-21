from decimal import Decimal

import pytest
from datetime import date


from app.api.products.service import get_get_flow_products
from app.api.products.schema import Product as ProductSchema
import app.api.products.service as app_service


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "products, flow_type, expected",
    (
        pytest.param(
            [ProductSchema(
            name="PrimeCredit",
            max_amount=1000,
            term_days=120,
            interest_rate_daily=Decimal("1.2"),
            id=0
        )],
            "Repeater",
            1,
            id="pioneer",
        ),
        pytest.param(
            [
            ProductSchema(
            name="PrimeCredit",
            max_amount=1000,
            term_days=120,
            interest_rate_daily=Decimal("1.2"),
            id=0
        )],
            "Pioneer",
            1,
            id="repeater",
        ),
        pytest.param(
            [],
            "Repeater",
            0,
            id="empty",
        ),
    ),
)
async def test_get_get_flow_products_successful(products, flow_type, expected, monkeypatch):
    async def mock_get_products_by_flow_type(*args, **kwargs):
        return products
    monkeypatch.setattr(app_service, "get_products_by_flow_type", mock_get_products_by_flow_type)

    get_flow_products = get_get_flow_products(None)

    result = await get_flow_products(flow_type)
    assert len(result) == expected
