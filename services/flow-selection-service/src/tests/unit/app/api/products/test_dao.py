import pytest

from app.api.products.dao import get_all_products, get_client_id_by_number, post_client
from app.api.products.schema import ClientCreate as ClientCreateSchema
from app.api.products.models import Client as ClientModel
from app.api.products.schema import PhoneNumber as PhoneNumberSchema


@pytest.mark.parametrize(
    "phone_number, expected",
    (
        pytest.param(
            PhoneNumberSchema(phone_number="71234567890"), 0, id="client_exists"
        ),
        pytest.param(
            PhoneNumberSchema(phone_number="70000000000"), -1, id="client_not_exists"
        ),
    ),
)
def test_get_client_id_by_number(phone_number, expected, mock_client_db):
    print(mock_client_db)
    result = get_client_id_by_number(db=mock_client_db, phone_number=phone_number)

    assert result == expected


def test_post_client_successful(mock_client_db):
    mock_client = ClientCreateSchema(phone_number="79000000000")
    result = post_client(db=mock_client_db, client=mock_client)

    assert isinstance(result, ClientModel)


def test_get_all_products_pioneer_3(mock_pioneer_product_db):
    result = get_all_products(db=mock_pioneer_product_db)

    assert len(result) == 3

def test_get_all_products_repeater_2(mock_repeater_product_db):
    result = get_all_products(db=mock_repeater_product_db)

    assert len(result) == 2