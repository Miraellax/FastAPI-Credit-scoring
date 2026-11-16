from unittest.mock import AsyncMock

import pytest
from requests.exceptions import RetryError

from src.app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema
import src.app.kafka_producer
from src.app.api.scoring.storage.repository.data_service_repository import (
    DataServiceClientRepository,
)


@pytest.mark.asyncio
async def test_post_client_and_history_successful(
    get_mock_user_data_create, get_mock_history_create, monkeypatch, get_mock_settings
):

    mock_kafka_producer = AsyncMock()
    monkeypatch.setattr(
        src.app.kafka_producer.KafkaProducer, "send", mock_kafka_producer.send
    )
    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings, session=None, kafka_producer=mock_kafka_producer
    )

    result = await mock_repository.post_client_and_history(
        client=get_mock_user_data_create,
        history=get_mock_history_create,
        endpoint_data=None,
    )

    mock_kafka_producer.send.assert_called_once()
    assert result == 201


@pytest.mark.asyncio
async def test_post_client_and_history_kafka_unavailable(
    get_mock_user_data_create, get_mock_history_create, monkeypatch, get_mock_settings
):
    def mock_kafka_failure(*args, **kwargs):
        raise Exception()

    mock_kafka_producer = AsyncMock()
    monkeypatch.setattr(mock_kafka_producer, "send", mock_kafka_failure)
    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings, session=None, kafka_producer=mock_kafka_producer
    )

    result = await mock_repository.post_client_and_history(
        client=get_mock_user_data_create,
        history=get_mock_history_create,
        endpoint_data=None,
    )

    assert result == 200


@pytest.mark.asyncio
async def test_post_history_successful(
    get_mock_history_create, monkeypatch, get_mock_settings
):
    mock_kafka_producer = AsyncMock()
    monkeypatch.setattr(
        src.app.kafka_producer.KafkaProducer, "send", mock_kafka_producer.send
    )
    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings, session=None, kafka_producer=mock_kafka_producer
    )

    result = await mock_repository.post_history(
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        history=get_mock_history_create,
        endpoint_data=None,
    )

    assert result == 201


@pytest.mark.asyncio
async def test_post_history_server_unavailable(
    get_mock_history_create, monkeypatch, get_mock_settings
):
    def mock_kafka_failure(*args, **kwargs):
        raise Exception

    mock_kafka_producer = AsyncMock()
    monkeypatch.setattr(mock_kafka_producer, "send", mock_kafka_failure)
    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings, session=None, kafka_producer=mock_kafka_producer
    )

    result = await mock_repository.post_history(
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        history=get_mock_history_create,
        endpoint_data=None,
    )

    assert result == 200


def test_get_client_data_by_number_repeater(
    get_mock_settings, mock_get_user_data_response
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return MockUserDataServiceResponse()

    class MockUserDataServiceResponse:
        status_code = 200

        def json(self):
            return mock_get_user_data_response

    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        kafka_producer=None,
    )

    result = mock_repository.get_client_data_by_phone(
        phone_number="",
        endpoint_data=None,
    )

    assert result[0] == 200


def test_get_client_data_by_phone_pioneer(
    get_mock_settings, mock_get_user_data_response
):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            return MockUserDataServiceResponse()

    class MockUserDataServiceResponse:
        status_code = 404

        def json(self):
            return None

    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        kafka_producer=None,
    )

    result = mock_repository.get_client_data_by_phone(
        phone_number="",
        endpoint_data=None,
    )

    assert result[0] == 404


def test_get_client_data_by_number_server_unavailable(get_mock_settings):
    class MockUserDataServiceSession:
        def get(self, *args, **kwargs):
            raise RetryError()

    mock_repository = DataServiceClientRepository(
        settings=get_mock_settings,
        session=MockUserDataServiceSession(),
        kafka_producer=None,
    )

    result = mock_repository.get_client_data_by_phone(
        phone_number="",
        endpoint_data=None,
    )
    assert result[0] == 500
