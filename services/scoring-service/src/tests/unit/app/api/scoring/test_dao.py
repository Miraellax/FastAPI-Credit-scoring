from unittest.mock import AsyncMock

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
import app.kafka_producer

@pytest.mark.asyncio
async def test_post_client_and_history_successful(get_mock_kafka_settings,
                                                  get_mock_user_data_create,
                                                  get_mock_history_create,
                                                  monkeypatch):

    mock_kafka_producer = AsyncMock()
    monkeypatch.setattr(app.kafka_producer.KafkaProducer, "send", mock_kafka_producer.send)

    result = await post_client_and_history(
        client=get_mock_user_data_create,
        history=get_mock_history_create,
        kafka_config=get_mock_kafka_settings,
        kafka_producer=mock_kafka_producer,
        endpoint_data=None,
    )

    mock_kafka_producer.send.assert_called_once()
    assert result == 201


@pytest.mark.asyncio
async def test_post_client_and_history_kafka_unavailable(get_mock_kafka_settings,
                                                          get_mock_user_data_create,
                                                          get_mock_history_create,
                                                          monkeypatch):
    def mock_kafka_failure(*args, **kwargs):
        raise Exception 
    
    monkeypatch.setattr(app.kafka_producer.KafkaProducer, "send", mock_kafka_failure)

    result = await post_client_and_history(
        client=get_mock_user_data_create,
        history=get_mock_history_create,
        kafka_config=get_mock_kafka_settings,
        kafka_producer=None,
        endpoint_data=None,
    )

    assert result == 200


@pytest.mark.asyncio
async def test_post_history_successful(get_mock_kafka_settings,
                                       get_mock_history_create,
                                       monkeypatch):
    mock_kafka_producer = AsyncMock()
    monkeypatch.setattr(app.kafka_producer.KafkaProducer, "send", mock_kafka_producer.send)

    result = await post_history(
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        history=get_mock_history_create,
        kafka_config=get_mock_kafka_settings,
        kafka_producer=mock_kafka_producer,
        endpoint_data=None,
    )

    assert result == 201


@pytest.mark.asyncio
async def test_post_history_server_unavailable(get_mock_kafka_settings,
                                               get_mock_history_create,
                                               monkeypatch):
    def mock_kafka_failure(*args, **kwargs):
        raise Exception 
    
    monkeypatch.setattr(app.kafka_producer.KafkaProducer, "send", mock_kafka_failure)

    result = await post_history(
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        history=get_mock_history_create,
        kafka_config=get_mock_kafka_settings,
        kafka_producer=None,
        endpoint_data=None,
    )

    assert result == 200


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
