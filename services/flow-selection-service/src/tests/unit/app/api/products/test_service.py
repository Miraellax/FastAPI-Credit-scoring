import pytest
from requests import Session
from fastapi import HTTPException

from app.api.products.schema import FlowType, Settings
from app.api.products.schema import PhoneNumber as PhoneNumberSchema
from app.api.products.service import (
    get_flow_resolver,
    get_get_flow_products,
    get_data_service_config,
    get_user_data_session,
)
import app.api.products.service


def test_get_user_data_session():
    settings = Settings(
        base_url="127.0.0.1:80", timeout=1, retries_max_attempts=2, retries_delay=1
    )
    session = get_user_data_session(settings=settings)

    assert isinstance(session, Session)


@pytest.mark.parametrize(
    "status_code, expected",
    (
        pytest.param(
            200,
            FlowType.REPEATER,
            id="repeater",
        ),
        pytest.param(
            404,
            FlowType.PIONEER,
            id="pioneer",
        ),
    ),
)
def test_resolve_flow_successful_post_client(
    status_code, expected, get_mock_settings, get_mock_user_data_create, monkeypatch
):
    def mock_check_client_by_number(*args, **kwargs):
        return status_code

    def mock_post_client(*args, **kwargs):
        return 201

    monkeypatch.setattr(
        app.api.products.service, "check_client_by_number", mock_check_client_by_number
    )
    monkeypatch.setattr(app.api.products.service, "post_client", mock_post_client)

    resolve_flow = get_flow_resolver(
        user_data_settings=get_mock_settings, user_data_session=None
    )

    result = resolve_flow(get_mock_user_data_create, None)

    assert result is expected


def test_resolve_flow_post_client_service_unavailable(
    get_mock_settings, get_mock_user_data_create, monkeypatch
):
    def mock_check_client_by_number(*args, **kwargs):
        return 404

    def mock_post_client(*args, **kwargs):
        return 500

    monkeypatch.setattr(
        app.api.products.service, "check_client_by_number", mock_check_client_by_number
    )
    monkeypatch.setattr(app.api.products.service, "post_client", mock_post_client)

    resolve_flow = get_flow_resolver(
        user_data_settings=get_mock_settings, user_data_session=None
    )

    with pytest.raises(HTTPException):
        resolve_flow(get_mock_user_data_create, None)


def test_resolve_flow_check_client_service_unavailable(
    get_mock_settings, get_mock_user_data_create, monkeypatch
):
    def mock_check_client_by_number(*args, **kwargs):
        return 500

    def mock_post_client(*args, **kwargs):
        return 500

    monkeypatch.setattr(
        app.api.products.service, "check_client_by_number", mock_check_client_by_number
    )
    monkeypatch.setattr(app.api.products.service, "post_client", mock_post_client)

    resolve_flow = get_flow_resolver(
        user_data_settings=get_mock_settings, user_data_session=None
    )

    with pytest.raises(HTTPException):
        resolve_flow(get_mock_user_data_create, None)


@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(FlowType.REPEATER, 3, id="repeater"),
        pytest.param(FlowType.PIONEER, 3, id="pioneer"),
    ),
)
def test_get_flow_products(
    flow_type, expected, mock_repeater_product_db, mock_pioneer_product_db
):
    get_flow_products = get_get_flow_products(
        products_pioneer=mock_pioneer_product_db,
        products_repeater=mock_repeater_product_db,
    )

    result = get_flow_products(flow_type)

    assert len(result) == expected
