from decimal import Decimal

import pytest

from src.app.api.products.domain.schema import Product as ProductSchema


def test_product_validation_succesful():
    ProductSchema(
        id=0,
        name="PrimeCredit",
        max_amount=150000,
        interest_rate_daily=Decimal("1.2"),
        term_days=120,
    )


@pytest.mark.parametrize(
    "max_amount, expected",
    (
        pytest.param(-1, ValueError, id="negative"),
        pytest.param(0, ValueError, id="zero"),
    ),
)
def test_product_max_amount_validation_error(max_amount, expected):
    with pytest.raises(expected):
        ProductSchema(
            id=0,
            name="PrimeCredit",
            max_amount=max_amount,
            interest_rate_daily=Decimal("1.2"),
            term_days=120,
        )


@pytest.mark.parametrize(
    "term_days, expected",
    (
        pytest.param(-1, ValueError, id="negative"),
        pytest.param(0, ValueError, id="zero"),
    ),
)
def test_product_term_days_validation_error(term_days, expected):
    with pytest.raises(expected):
        ProductSchema(
            id=0,
            name="PrimeCredit",
            max_amount=10000,
            interest_rate_daily=Decimal("1.2"),
            term_days=term_days,
        )
