import pytest
from fastapi import Response
from fastapi import HTTPException
from requests.exceptions import RetryError

from app.api.products.dao import get_all_products, post_client, check_client_by_number


def test_check_client_by_number_successful(get_mock_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            return Response(status_code=200)

    result = check_client_by_number(
        phone_number="",
        settings=get_mock_settings,
        session=MockUserDataSession(), 
        endpoint_data=None,
    )

    assert result == 200


def test_check_client_by_number_server_unavailable(get_mock_settings):
    class MockUserDataSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    result = check_client_by_number(
        phone_number="",
        settings=get_mock_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )
    assert result == 500


def test_post_client_successful(get_mock_settings, get_mock_user_data_create):
    class MockUserDataSession:
        def put(self, *args, **kwargs):
            return Response(status_code=201)

    result = post_client(
        client=get_mock_user_data_create,
        settings=get_mock_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert result == 201


def test_post_client_server_unavailable(get_mock_settings, get_mock_user_data_create):
    class MockUserDataSession:
        def put(self, *args, **kwargs):
            raise RetryError()

    result = post_client(
        client=get_mock_user_data_create,
        settings=get_mock_settings,
        session=MockUserDataSession(),
        endpoint_data=None,
    )

    assert result == 500


def test_get_all_products_pioneer_3(mock_pioneer_product_db):
    result = get_all_products(db=mock_pioneer_product_db)

    assert len(result) == 3


def test_get_all_products_repeater_3(mock_repeater_product_db):
    result = get_all_products(db=mock_repeater_product_db)

    assert len(result) == 3
