import pytest

from app.api.products.schema import FlowType
from app.api.products.schema import PhoneNumber as PhoneNumberSchema
from app.api.products.service import get_flow_resolver, get_get_flow_products


@pytest.mark.parametrize(
    "phone_number, expected",
    (
        pytest.param(
            PhoneNumberSchema(phone_number="71234567890"),
            FlowType.REPEATER,
            id="repeater",
        ),
        pytest.param(
            PhoneNumberSchema(phone_number="70000000000"),
            FlowType.PIONEER,
            id="pioneer",
        ),
    ),
)
def test_resolve_flow(phone_number, expected, mock_client_db):
    resolve_flow = get_flow_resolver(clients=mock_client_db)

    result = resolve_flow(phone_number=phone_number)

    assert result is expected


@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(FlowType.REPEATER, 2, id="repeater"),
        pytest.param(FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_get_flow_products(flow_type, expected, mock_repeater_product_db, mock_pioneer_product_db):
    get_flow_products = get_get_flow_products(products_pioneer=mock_pioneer_product_db, 
                                              products_repeater=mock_repeater_product_db)

    result = get_flow_products(flow_type=flow_type)

    assert len(result) == expected
