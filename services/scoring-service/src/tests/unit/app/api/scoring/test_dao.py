import pytest
import json
from datetime import date
from fastapi import status
from requests import Response
from requests.exceptions import RetryError

from app.api.scoring.schema import UserDataCreate as UserDataCreateSchema
from app.api.scoring.schema import UserData as UserDataSchema
from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.schema import History as HistorySchema
from app.api.scoring.schema import ProductStatuses
from app.api.scoring.schema import HistoryCreate as HistoryCreateSchema
from app.api.scoring.dao import post_client_and_history, post_history, get_client_data_by_number, post_client_and_history
from app.api.scoring.schema import EmploymentType

def test_post_client_and_history_successful(get_mock_settings,
                                            get_mock_user_data_create,
                                            get_mock_history_create):
    class MockUserDataServiceResponse():
        status_code = 201
    class MockUserDataServiceSession:
        def put(self, *args, **kwargs):
            return MockUserDataServiceResponse()

    result = post_client_and_history(
        client=get_mock_user_data_create,
        history=get_mock_history_create,
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        endpoint_data=None,
    )

    assert result == 201


def test_post_client_and_history_server_unavailable(get_mock_settings,
                                                    get_mock_user_data_create,
                                                    get_mock_history_create):
    class MockUserDataServiceSession:
        def put(self, *args, **kwargs):
            raise RetryError()

    result = post_client_and_history(
        client=get_mock_user_data_create,
        history=get_mock_history_create,
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        endpoint_data=None,
    )

    assert result == 500


def test_post_history_successful(get_mock_settings,
                                 get_mock_history_create):
    class MockUserDataServiceResponse():
        status_code = 201
    class MockUserDataServiceSession:
        def put(self, *args, **kwargs):
            return MockUserDataServiceResponse()

    result = post_history(
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        history=get_mock_history_create,
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        endpoint_data=None,
    )

    assert result == 201


def test_post_history_server_unavailable(get_mock_settings,
                                                    get_mock_history_create):
    class MockUserDataServiceSession:
        def put(self, *args, **kwargs):
            raise RetryError()

    result = post_history(
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        history=get_mock_history_create,
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        endpoint_data=None,
    )

    assert result == 500


def test_get_client_data_by_number_repeater(get_mock_settings, mock_get_user_data_response, monkeypatch):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return MockUserDataServiceResponse()
    class MockUserDataServiceResponse:
        status_code = 200
        def json(self):
            return mock_get_user_data_response
    
    result = get_client_data_by_number(
        phone_number="",
        settings=get_mock_settings,
        session=MockUserDataServiceSession(), 
        endpoint_data=None,
    )

    assert result[0] == 200


def test_get_client_data_by_number_pioneer(get_mock_settings, mock_get_user_data_response):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return MockUserDataServiceResponse()
    class MockUserDataServiceResponse:
        status_code = 404
        def json(self):
            return None

    result = get_client_data_by_number(
        phone_number="",
        settings=get_mock_settings,
        session=MockUserDataServiceSession(), 
        endpoint_data=None,
    )

    assert result[0] == 404


def test_get_client_data_by_number_server_unavailable(get_mock_settings):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    result = get_client_data_by_number(
        phone_number="",
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        endpoint_data=None,
    )
    assert result[0] == 500
