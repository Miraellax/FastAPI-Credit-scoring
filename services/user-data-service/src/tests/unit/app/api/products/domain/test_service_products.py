from decimal import Decimal

import pytest
from datetime import date


from src.app.api.products.domain.service import ProductRepository, get_get_flow_products
from src.app.api.products.domain.schema import Product as ProductSchema
import src.app.api.products.domain.service as app_service


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "products, flow_type, expected",
    (
        pytest.param(
            [
                ProductSchema(
                    name="PrimeCredit",
                    max_amount=1000,
                    term_days=120,
                    interest_rate_daily=Decimal("1.2"),
                    id=0,
                )
            ],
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
                    id=0,
                )
            ],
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
async def test_get_get_flow_products_successful(products, flow_type, expected):
    class MockRepository(ProductRepository):
        async def get_products_by_flow_type(self, *args, **kwargs):
            return products

    get_flow_products = get_get_flow_products(MockRepository())

    result = await get_flow_products(flow_type)
    assert len(result) == expected
