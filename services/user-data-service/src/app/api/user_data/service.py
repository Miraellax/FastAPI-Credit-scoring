from collections.abc import Callable, Coroutine, Sequence
from datetime import date
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...database import get_db
from .dao import (
    get_client_data_by_number,
    get_history_by_id,
    get_history_by_owner_id,
    post_client,
    post_history,
    update_client,
    update_history_close,
)
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .schema import UserDataEditable as UserDataEditableSchema


def get_get_client_by_number(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[[PhoneNumberSchema], Coroutine[Any, Any, UserDataSchema | None]]:
    async def get_client_by_number(
        phone_number: PhoneNumberSchema,
    ) -> UserDataSchema | None:
        return await get_client_data_by_number(db=db, phone_number=phone_number)

    return get_client_by_number


def get_get_client_history(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[[int], Coroutine[Any, Any, Sequence[HistorySchema]]]:
    async def get_client_history(client_id: int) -> Sequence[HistorySchema]:
        return await get_history_by_owner_id(db=db, client_id=client_id)

    return get_client_history


def get_get_history_by_loan_id(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[[str], Coroutine[Any, Any, HistorySchema | None]]:
    async def get_history_by_loan_id(loan_id: str) -> HistorySchema | None:
        return await get_history_by_id(db=db, loan_id=loan_id)

    return get_history_by_loan_id


def get_post_profile_data(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[
    [UserDataEditableSchema, PhoneNumberSchema], Coroutine[Any, Any, UserDataSchema]
]:
    async def post_profile_data(
        profile: UserDataEditableSchema, phone_number: PhoneNumberSchema
    ) -> UserDataSchema:
        client = UserDataCreateSchema(
            age=profile.age,
            monthly_income=profile.monthly_income,
            employment_type=profile.employment_type,
            has_property=profile.has_property,
            phone=phone_number,
        )
        return await post_client(db=db, client=client)

    return post_profile_data


def get_post_history_data(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[[int, HistorySchema], Coroutine[Any, Any, HistorySchema]]:
    async def post_history_data(
        owner_id: int, loan_data: HistorySchema
    ) -> HistorySchema:
        history = HistoryCreateSchema(
            product_name=loan_data.product_name,
            amount=loan_data.amount,
            issue_date=loan_data.issue_date,
            term_days=loan_data.term_days,
            status=loan_data.status,
            close_date=loan_data.close_date,
            loan_id=loan_data.loan_id,
            owner_id=owner_id,
        )
        return await post_history(db=db, history=history)

    return post_history_data


def get_update_profile_data_by_phone_number(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[
    [UserDataEditableSchema, PhoneNumberSchema],
    Coroutine[Any, Any, UserDataSchema | None],
]:
    async def update_profile_data_by_phone_number(
        profile: UserDataEditableSchema, phone_number: PhoneNumberSchema
    ) -> UserDataSchema | None:
        old_client = await get_client_data_by_number(db=db, phone_number=phone_number)
        if old_client is None:
            raise KeyError("Профиль клиента для обновления данных не найден")

        client = UserDataSchema(
            id=old_client.id,
            age=profile.age,
            monthly_income=profile.monthly_income,
            employment_type=profile.employment_type,
            has_property=profile.has_property,
            phone=phone_number,
        )
        result = await update_client(db=db, client=client)
        if result is None:
            raise ValueError("Не удалось обновить данные клиента")

        return result

    return update_profile_data_by_phone_number


def get_update_loan_close_date(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Callable[[str, date], Coroutine[Any, Any, HistorySchema | None]]:
    async def update_loan_close_date(
        loan_id: str, close_date: date
    ) -> HistorySchema | None:
        result = await update_history_close(
            db=db, loan_id=loan_id, close_date=close_date
        )

        if result is None:
            raise Exception("История не была обновлена - история не найдена")
        return result

    return update_loan_close_date
