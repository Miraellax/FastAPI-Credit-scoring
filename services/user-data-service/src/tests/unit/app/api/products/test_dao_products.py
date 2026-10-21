import pytest
from datetime import date
from sqlalchemy.exc import IntegrityError

from app.api.products.schema import Product as ProductSchema
from app.api.products.schema import FlowType
from app.api.products.dao import (
    get_flow_types_dict,
    get_products_by_flow_type
)

@pytest.mark.asyncio
@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(
            FlowType("Repeater"),
            3,
            id="repeater",
        ),
        pytest.param(
            FlowType("Pioneer"),
            3,
            id="pioneer",
        ),
    ),
)
async def test_get_products_by_flow_type_successful(create_and_delete_database, get_mock_db, flow_type, expected):
    result = await get_products_by_flow_type(db=get_mock_db, flow_type=flow_type)

    assert isinstance(result[0], ProductSchema)
    assert len(result) == expected


@pytest.mark.asyncio
async def test_get_products_by_flow_type_error_unknown_flow_type(create_and_delete_database, get_mock_db):
    with pytest.raises(ValueError):
        await get_products_by_flow_type(db=get_mock_db, flow_type=FlowType("unknown")) # pyright: ignore[reportArgumentType]


@pytest.mark.asyncio
async def test_get_flow_types_dict(create_and_delete_database, get_mock_db,):
    result = await get_flow_types_dict(db=get_mock_db)

    assert len(result) == 2
    for ft_value, ft_id in result.items():
        assert FlowType(ft_value)

# async def test_get_client_data_by_number_not_found(create_and_delete_database, get_mock_db):
#     phone_number = PhoneNumberSchema(phone_number="71111111111")

#     result = await get_client_data_by_number(db=get_mock_db, phone_number=phone_number)

#     assert result is None


# @pytest.mark.asyncio
# async def test_post_client_successful(create_and_delete_database, get_mock_db):
#     new_client = UserDataCreateSchema(
#         phone=PhoneNumberSchema(phone_number="70123456789"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     result = await post_client(db=get_mock_db, client=new_client)

#     assert isinstance(result, UserDataSchema)


# @pytest.mark.asyncio
# async def test_post_client_duplicate_phone_number(create_and_delete_database, get_mock_db):
#     new_client = UserDataCreateSchema(
#         phone=PhoneNumberSchema(phone_number="70123456789"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     with pytest.raises(IntegrityError):
#         await post_client(db=get_mock_db, client=new_client)
#         await post_client(db=get_mock_db, client=new_client)


# @pytest.mark.asyncio
# async def test_post_history_successful(create_and_delete_database, get_mock_db):
#     new_history = HistoryCreateSchema(
#         loan_id="loan_70000000000_20260929000000",
#         owner_id=1,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 29),
#         term_days=120,
#         status=ProductStatuses.OPEN,
#         close_date=None,
#     )
#     result = await post_history(db=get_mock_db, history=new_history)

#     assert isinstance(result, HistorySchema)


# @pytest.mark.asyncio
# async def test_post_history_duplicate_loan_id(create_and_delete_database, get_mock_db):
#     new_history = HistoryCreateSchema(
#         loan_id="loan_70000000000_20260929000000",
#         owner_id=1,
#         product_name="PrimeCredit",
#         amount=150000,
#         issue_date=date(2026, 9, 29),
#         term_days=120,
#         status=ProductStatuses.OPEN,
#         close_date=None,
#     )
#     with pytest.raises(IntegrityError):
#         await post_history(db=get_mock_db, history=new_history)
#         await post_history(db=get_mock_db, history=new_history)


# @pytest.mark.asyncio
# @pytest.mark.parametrize(
#     "owner_id, expected",
#     (
#         pytest.param(-1, 0, id="successful_0"),
#         pytest.param(2, 1, id="successful_1"),
#     ),
# )
# async def test_get_history_by_owner_id(owner_id, expected, create_and_delete_database, get_mock_db):
#     result = await get_history_by_owner_id(db=get_mock_db, client_id=owner_id)

#     assert len(result) == expected
#     if len(result) != 0:
#         assert isinstance(result[0], HistorySchema)


# @pytest.mark.asyncio
# async def test_get_history_by_id_successful(create_and_delete_database, get_mock_db):
#     loan_id = "loan_70000000001_20261027000000"

#     result = await get_history_by_id(db=get_mock_db, loan_id=loan_id)

#     assert isinstance(result, HistorySchema)


# @pytest.mark.asyncio
# async def test_get_history_by_id_not_found(create_and_delete_database, get_mock_db):
#     loan_id = "loan_not_found"

#     result = await get_history_by_id(db=get_mock_db, loan_id=loan_id)

#     assert result is None


# @pytest.mark.asyncio
# async def test_update_client_successful(create_and_delete_database, get_mock_db):
#     new_client = UserDataSchema(
#         id=1,
#         phone=PhoneNumberSchema(phone_number="70000000001"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     result = await update_client(db=get_mock_db, client=new_client)

#     assert isinstance(result, UserDataSchema)


# @pytest.mark.asyncio
# async def test_update_client_not_found(create_and_delete_database, get_mock_db):
#     new_client = UserDataSchema(
#         id=-1,
#         phone=PhoneNumberSchema(phone_number="78800000000"),
#         age=20,
#         monthly_income=10000,
#         employment_type=EmploymentType.FREELANCE,
#         has_property=True,
#     )
#     result = await update_client(db=get_mock_db, client=new_client)

#     assert result is None


# @pytest.mark.asyncio
# async def test_update_history_close_successful(create_and_delete_database, get_mock_db):
#     loan_id = "loan_70000000001_20260927000000"
#     close_date = date(2027, 9, 27)

#     result = await update_history_close(
#         db=get_mock_db, loan_id=loan_id, close_date=close_date
#     )

#     assert isinstance(result, HistorySchema)


# @pytest.mark.asyncio
# async def test_update_history_close_not_found(create_and_delete_database, get_mock_db):
#     loan_id = "loan_not_found"
#     close_date = date(2027, 9, 27)

#     result = await update_history_close(db=get_mock_db, loan_id=loan_id, close_date=close_date)
    
#     assert result is None


# @pytest.mark.asyncio
# async def test_get_employment_type_id_not_found(create_and_delete_database, get_mock_db):
#     employment_type = "not_found"

#     result = await get_employment_type_id(db=get_mock_db, employment_type=employment_type)

#     assert result is None


# @pytest.mark.asyncio
# async def test_get_employment_type_by_id_not_found(create_and_delete_database, get_mock_db):
#     id = -1

#     result = await get_employment_type_by_id(db=get_mock_db, id=id)

#     assert result is None