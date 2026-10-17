import pytest
import json
from fastapi import status, Response, HTTPException

from app.api.scoring.service import ScoringDecisionType
from app.service import app
from app.api.scoring.service import get_data_service_config, get_user_data_session
from app.kafka_producer import KafkaProducer, get_kafka_config
from app.api.scoring.schema import KafkaSettings
import app.kafka_producer as app_kafka_producer
from unittest.mock import AsyncMock


# @pytest.mark.asyncio
# @pytest.mark.parametrize(
#     "user_data, expected_product_name",
#     (
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 18,
#                 "monthly_income": 10000,
#                 "employment_type": "Full_time",
#                 "has_property": False,
#             },
#             "MicroLoan",
#             id="microloan",
#         ),
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 30,
#                 "monthly_income": 30000,
#                 "employment_type": "Full_time",
#                 "has_property": False,
#             },
#             "QuickMoney",
#             id="quickmoney",
#         ),
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 28,
#                 "monthly_income": 45000,
#                 "employment_type": "Full_time",
#                 "has_property": True,
#             },
#             "ConsumerLoan",
#             id="consumerloan",
#         ),
#     ),
# )
# async def test_post_get_pioneer_client_scoring_successful(
#     test_client,
#     user_data,
#     expected_product_name,
#     get_mock_kafka_settings,
#     monkeypatch
# ):
#     body = {
#         "user_data": user_data,
#         "products": [
#             {
#                 "name": "MicroLoan",
#                 "max_amount": 3000000,
#                 "term_days": 30,
#                 "interest_rate_daily": 2.0,
#                 "id": 0,
#             },
#             {
#                 "name": "QuickMoney",
#                 "max_amount": 1500000,
#                 "term_days": 15,
#                 "interest_rate_daily": 2.5,
#                 "id": 1,
#             },
#             {
#                 "name": "ConsumerLoan",
#                 "max_amount": 50000000,
#                 "term_days": 90,
#                 "interest_rate_daily": 1.5,
#                 "id": 2,
#             },
#         ],
#     }

#     mock_producer = AsyncMock()
#     monkeypatch.setattr(app_kafka_producer.KafkaProducer, "send", mock_producer.send)
#     app.dependency_overrides[get_kafka_config] = lambda: get_mock_kafka_settings
#     # bootstrap_servers = kafka_container.get_bootstrap_server()
#     # mock_kafka_settings = KafkaSettings(
#     #     kafka_bootstrap_server = bootstrap_servers,
#     #     kafka_topics={"scoring_results": "scoring_results"}
#     # )
#     # mock_kafka_producer = KafkaProducer(mock_kafka_settings)
#     # await mock_kafka_producer.start()

#     # await mock_kafka_producer.send(topic="scoring_results", 
#     #                                message=user_data)
    
#     response = test_client.post("/api/scoring/pioneer", json=body)

#     assert response.status_code == status.HTTP_200_OK
#     assert response.json()["decision"] == ScoringDecisionType.ACCEPTED.value
#     assert response.json()["product"]["name"] == expected_product_name


# @pytest.mark.parametrize(
#     "user_data",
#     (
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 18,
#                 "monthly_income": 10000,
#                 "employment_type": "Full_time",
#                 "has_property": False,
#             },
#             id="microloan",
#         ),
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 30,
#                 "monthly_income": 30000,
#                 "employment_type": "Full_time",
#                 "has_property": False,
#             },
#             id="quickmoney",
#         ),
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 28,
#                 "monthly_income": 45000,
#                 "employment_type": "Full_time",
#                 "has_property": True,
#             },
#             id="consumerloan",
#         ),
#     ),
# )
# def test_post_get_pioneer_client_scoring_empty_products(test_client,
#                                                         user_data,
#                                                         get_mock_settings):
#     class MockUserDataServiceSession:
#         def get(self, *args, **kwargs):
#             return MockUserDataServiceResponse(404) # type: ignore [no-untyped-call]
#         def put(self, *args, **kwargs):
#             return MockUserDataServiceResponse(201) # type: ignore [no-untyped-call]
#     class MockUserDataServiceResponse:
#         def __init__(self, status_code):
#             self.status_code = status_code
#         def json(self):
#             return None


#     app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
#     app.dependency_overrides[get_user_data_session] = lambda: (
#         MockUserDataServiceSession()
#     )
#     body = {"user_data": user_data, "products": []}

#     response = test_client.post("/api/scoring/pioneer", json=body)

#     assert response.status_code == status.HTTP_200_OK
#     assert response.json()["decision"] == ScoringDecisionType.REJECTED.value
#     assert response.json()["product"] is None


# @pytest.mark.parametrize(
#     "user_data",
#     (
#         pytest.param(
#             {
#                 "phone": {"phone_number": "aboba"},
#                 "age": 18,
#                 "monthly_income": 10000,
#                 "employment_type": "Full_time",
#                 "has_property": False,
#             },
#             id="phone_number",
#         ),
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": -5,
#                 "monthly_income": 30000,
#                 "employment_type": "Full_time",
#                 "has_property": False,
#             },
#             id="age",
#         ),
#         pytest.param(
#             {
#                 "phone": {"phone_number": "79123456789"},
#                 "age": 28,
#                 "monthly_income": 45000,
#                 "employment_type": "unknown",
#                 "has_property": True,
#             },
#             id="employment_type",
#         ),
#     ),
# )
# def test_post_get_pioneer_client_scoring_unprocessable_content(test_client,
#                                                                user_data,
#                                                                get_mock_settings):
#     app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings

#     body = {"user_data": user_data, "products": []}

#     response = test_client.post("/api/scoring/pioneer", json=body)

#     assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


# @pytest.mark.parametrize(
#     "user_data, expected_product_name",
#     (
#         pytest.param(
#             {
#                 "client": {
#                     "age": 18,
#                     "monthly_income": 50000,
#                     "employment_type": "Freelance",
#                     "has_property": True,
#                     "phone": {
#                         "phone_number": "70000000004"
#                     },
#                     "id": 1
#                 },
#                 "history": []
#             },
#             "LoyaltyLoan",
#             id="loyaltyloan",
#         ),
#         pytest.param(
#             {
#                 "client": {
#                     "age": 18,
#                     "monthly_income": 50000,
#                     "employment_type": "Full_time",
#                     "has_property": True,
#                     "phone": {
#                         "phone_number": "70000000005"
#                     },
#                     "id": 1
#                 },
#                 "history": []
#             },
#             "AdvantagePlus",
#             id="advantageplus",
#         ),
#         pytest.param(
#             {
#                 "client": {
#                     "age": 26,
#                     "monthly_income": 50000,
#                     "employment_type": "Full_time",
#                     "has_property": True,
#                     "phone": {
#                         "phone_number": "70000000006"
#                     },
#                     "id": 2
#                 },
#                 "history": []
#             },
#             "PrimeCredit",
#             id="primecredit",
#         ),
#     ),
# )
# def test_post_get_repeater_client_scoring_successful(
#     test_client,
#     user_data,
#     expected_product_name,
#     get_mock_settings
# ):
#     body = {
#         "phone_number": {
#             "phone_number": user_data["client"]["phone"]["phone_number"]
#         },
#         "products": [
#             {
#             "name": "LoyaltyLoan",
#             "max_amount": 50000,
#             "term_days": 60,
#             "interest_rate_daily": 1.8,
#             "id": 0
#             },
#             {
#             "name": "AdvantagePlus",
#             "max_amount": 120000,
#             "term_days": 90,
#             "interest_rate_daily": 1.6,
#             "id": 1
#             },
#             {
#             "name": "PrimeCredit",
#             "max_amount": 150000,
#             "term_days": 120,
#             "interest_rate_daily": 1.4,
#             "id": 2
#             },
#         ]
#     }
#     class MockUserDataServiceSession:
#         def get(self, *args, **kwargs):
#             return MockUserDataServiceResponse(200) # type: ignore [no-untyped-call]
#         def put(self, *args, **kwargs):
#             return MockUserDataServiceResponse(201) # type: ignore [no-untyped-call]
#     class MockUserDataServiceResponse:
#         def __init__(self, status_code):
#             self.status_code = status_code
#         def json(self):
#             return user_data


#     app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
#     app.dependency_overrides[get_user_data_session] = lambda: (
#         MockUserDataServiceSession()
#     )

#     response = test_client.post("/api/scoring/repeater", json=body)

#     assert response.status_code == status.HTTP_200_OK
#     assert response.json()["decision"] == ScoringDecisionType.ACCEPTED.value
#     assert response.json()["product"]["name"] == expected_product_name


# @pytest.mark.parametrize(
#     "user_data",
#     (
#         pytest.param(
#             {
#                 "client": {
#                     "age": 18,
#                     "monthly_income": 50000,
#                     "employment_type": "Freelance",
#                     "has_property": True,
#                     "phone": {
#                         "phone_number": "70000000004"
#                     },
#                     "id": 1
#                 },
#                 "history": []
#             },
#             id="loyaltyloan",
#         ),
#         pytest.param(
#             {
#                 "client": {
#                     "age": 18,
#                     "monthly_income": 50000,
#                     "employment_type": "Full_time",
#                     "has_property": True,
#                     "phone": {
#                         "phone_number": "70000000005"
#                     },
#                     "id": 1
#                 },
#                 "history": []
#             },
#             id="advantageplus",
#         ),
#         pytest.param(
#             {
#                 "client": {
#                     "age": 26,
#                     "monthly_income": 50000,
#                     "employment_type": "Full_time",
#                     "has_property": True,
#                     "phone": {
#                         "phone_number": "70000000006"
#                     },
#                     "id": 2
#                 },
#                 "history": []
#             },
#             id="primecredit",
#         ),
#     ),
# )
# def test_post_get_repeater_client_scoring_empty_products(test_client, user_data, get_mock_settings):
#     class MockUserDataServiceSession:
#         def get(self, *args, **kwargs):
#             return MockUserDataServiceResponse(200)  # type: ignore [no-untyped-call]
#         def put(self, *args, **kwargs):
#             return MockUserDataServiceResponse(201)  # type: ignore [no-untyped-call]
#     class MockUserDataServiceResponse:
#         def __init__(self, status_code):
#             self.status_code = status_code
#         def json(self):
#             return user_data

#     app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
#     app.dependency_overrides[get_user_data_session] = lambda: (
#         MockUserDataServiceSession()
#     )

#     body = {"phone_number": {"phone_number": user_data["client"]["phone"]["phone_number"]}, "products": []}
     
#     response = test_client.post("/api/scoring/repeater", json=body)

#     assert response.status_code == status.HTTP_200_OK
#     assert response.json()["decision"] == ScoringDecisionType.REJECTED.value
#     assert response.json()["product"] is None


# @pytest.mark.parametrize(
#     "phone_number, expected",
#     (
#         pytest.param("aboba",
#                      status.HTTP_422_UNPROCESSABLE_CONTENT,
#                      id="unprocessable_phone_number",),
#         pytest.param("79999999999",
#                      status.HTTP_404_NOT_FOUND,
#                      id="client_not_found",),
#     ),
# )
# def test_post_get_repeater_client_scoring_error(test_client, phone_number, expected, get_mock_settings):
#     class MockUserDataServiceSession:
#         def get(self, *args, **kwargs):
#             return MockUserDataServiceResponse(404) # type: ignore [no-untyped-call]
#     class MockUserDataServiceResponse:
#         def __init__(self, status_code):
#             self.status_code = status_code


#     app.dependency_overrides[get_data_service_config] = lambda: get_mock_settings
#     app.dependency_overrides[get_user_data_session] = lambda: (
#         MockUserDataServiceSession()
#     )

#     body = {"phone_number": {"phone_number": phone_number}, "products": []}
     
#     response = test_client.post("/api/scoring/repeater", json=body)

#     assert response.status_code == expected
