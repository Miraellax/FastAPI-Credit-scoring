import pytest
from datetime import date

from app.api.user_data.schema import UserDataCreate as UserDataCreateSchema
from app.api.user_data.schema import UserData as UserDataSchema
from app.api.user_data.schema import PhoneNumber as PhoneNumberSchema
from app.api.user_data.schema import History as HistorySchema
from app.api.user_data.schema import ProductStatuses
from app.api.user_data.schema import HistoryCreate as HistoryCreateSchema
from app.api.user_data.dao import (
    post_client,
    post_history,
    get_client_data_by_number,
    get_history_by_owner_id,
    get_history_by_id,
    update_client,
    update_history_close,
)
from app.api.user_data.schema import EmploymentType



# def test_get_client_data_by_number_successful(mock_client_db):
#     phone_number = PhoneNumberSchema(phone_number="70000000001")

#     result = get_client_data_by_number(db=mock_client_db, phone_number=phone_number)

#     assert isinstance(result, UserDataSchema)


# def test_get_client_data_by_number_not_found(mock_client_db):
#     phone_number = PhoneNumberSchema(phone_number="71111111111")

#     result = get_client_data_by_number(db=mock_client_db, phone_number=phone_number)

#     assert result is None


# def test_post_client_successful(mock_client_db):
#     new_client = UserDataCreateSchema(
#         phone=PhoneNumberSchema(phone_number="70123456789"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     result = post_client(db=mock_client_db, client=new_client)

#     assert isinstance(result, UserDataSchema)


# def test_post_client_duplicate_phone_number(mock_client_db):
#     new_client = UserDataCreateSchema(
#         phone=PhoneNumberSchema(phone_number="70123456789"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     with pytest.raises(KeyError):
#         post_client(db=mock_client_db, client=new_client)
#         post_client(db=mock_client_db, client=new_client)


# def test_post_history_successful(mock_history_db):
#     new_history = HistoryCreateSchema(
#         loan_id="loan_70000000000_20260929000000",
#         owner_id=0,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 29),
#         term_days=120,
#         status=ProductStatuses.OPEN,
#         close_date=None,
#     )
#     result = post_history(db=mock_history_db, history=new_history)

#     assert isinstance(result, HistorySchema)


# def test_post_history_duplicate_loan_id(mock_history_db):
#     new_history = HistoryCreateSchema(
#         loan_id="loan_70000000000_20260929000000",
#         owner_id=0,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 29),
#         term_days=120,
#         status=ProductStatuses.OPEN,
#         close_date=None,
#     )
#     with pytest.raises(KeyError):
#         post_history(db=mock_history_db, history=new_history)
#         post_history(db=mock_history_db, history=new_history)


# @pytest.mark.parametrize(
#     "owner_id, expected",
#     (
#         pytest.param(-1, 0, id="successful_0"),
#         pytest.param(1, 1, id="successful_1"),
#     ),
# )
# def test_get_history_by_owner_id(owner_id, expected, mock_history_db):
#     result = get_history_by_owner_id(db=mock_history_db, client_id=owner_id)

#     assert len(result) == expected
#     if len(result) != 0:
#         assert isinstance(result[0], HistorySchema)


# def test_get_history_by_id_successful(mock_history_db):
#     loan_id = "loan_70000000000_20260927000000"

#     result = get_history_by_id(db=mock_history_db, loan_id=loan_id)

#     assert isinstance(result, HistorySchema)


# def test_get_history_by_id_not_found(mock_history_db):
#     loan_id = "loan_not_found"

#     result = get_history_by_id(db=mock_history_db, loan_id=loan_id)

#     assert result is None


# def test_update_client_successful(mock_client_db):
#     new_client = UserDataSchema(
#         id=0,
#         phone=PhoneNumberSchema(phone_number="70000000000"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     result = update_client(db=mock_client_db, client=new_client)

#     assert isinstance(result, UserDataSchema)


# def test_update_client_not_found(mock_client_db):
#     new_client = UserDataSchema(
#         id=-1,
#         phone=PhoneNumberSchema(phone_number="78800000000"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     result = update_client(db=mock_client_db, client=new_client)

#     assert result is None


# def test_update_history_close_successful(mock_history_db):
#     loan_id = "loan_70000000000_20260927000000"
#     close_date = date(2027, 9, 27)

#     result = update_history_close(
#         db=mock_history_db, loan_id=loan_id, close_date=close_date
#     )

#     assert isinstance(result, HistorySchema)


# def test_update_history_close_not_found(mock_history_db):
#     loan_id = "loan_not_found"
#     close_date = date(2027, 9, 27)

#     with pytest.raises(KeyError):
#         update_history_close(db=mock_history_db, loan_id=loan_id, close_date=close_date)
