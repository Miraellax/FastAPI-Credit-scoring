import pytest
from fastapi import status

from app.api.products.schema import FlowType


@pytest.mark.parametrize(
    "phone_number, expected_flow_type, expected_product_length",
    (
        pytest.param("71234567890", FlowType.REPEATER, 2, id="repeater"),
        pytest.param("70000000000", FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_post_get_products_successful(
    test_client, phone_number, expected_flow_type, expected_product_length
):
    body = {"phone_number": {"phone_number": phone_number}}

    response = test_client.post("/api/products", json=body)

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["flow_type"] == expected_flow_type.value
    assert len(response.json()["available_products"]) == expected_product_length


def test_post_get_products_unproccesable_input(test_client):
    body = {"phone_number": {"phone_number": "aboba"}}

    response = test_client.post("/api/products", json=body)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
