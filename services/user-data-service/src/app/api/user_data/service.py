from collections.abc import Callable
from datetime import date
from typing import Annotated

from fastapi import Depends

from ...database import get_db_clients_connection, get_db_histories_connection
from .dao import (
    get_client_data_by_number,
    get_history_by_id,
    get_history_by_owner_id,
    post_client,
    post_history,
    update_client,
    update_history_close,
)
from .models import Client as ClientModel
from .models import History as HistoryModel
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .schema import UserDataEditable as UserDataEditableSchema


def get_get_client_by_number(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[PhoneNumberSchema], UserDataSchema | None]:
    def get_client_by_number(phone_number: PhoneNumberSchema) -> UserDataSchema | None:
        return get_client_data_by_number(db=clients, phone_number=phone_number)

    return get_client_by_number


def get_get_client_history(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[int], list[HistorySchema]]:
    def get_client_history(client_id: int) -> list[HistorySchema]:
        return get_history_by_owner_id(db=histories, client_id=client_id)

    return get_client_history


def get_get_history_by_loan_id(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[str], HistorySchema | None]:
    def get_history_by_loan_id(loan_id: str) -> HistorySchema | None:
        return get_history_by_id(db=histories, loan_id=loan_id)

    return get_history_by_loan_id


def get_post_profile_data(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema]:
    def post_profile_data(
        profile: UserDataEditableSchema, phone_number: PhoneNumberSchema
    ) -> UserDataSchema:
        client = UserDataCreateSchema(
            age=profile.age,
            monthly_income=profile.monthly_income,
            employment_type=profile.employment_type,
            has_property=profile.has_property,
            phone=phone_number,
        )
        return post_client(db=clients, client=client)

    return post_profile_data


def get_post_history_data(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[int, HistorySchema], HistorySchema]:
    def post_history_data(owner_id: int, loan_data: HistorySchema) -> HistorySchema:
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
        return post_history(db=histories, history=history)

    return post_history_data


def get_update_profile_data_by_phone_number(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema | None]:
    def update_profile_data_by_phone_number(
        profile: UserDataEditableSchema, phone_number: PhoneNumberSchema
    ) -> UserDataSchema | None:
        old_client = get_client_data_by_number(db=clients, phone_number=phone_number)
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
        result = update_client(db=clients, client=client)
        if result is None:
            raise ValueError("Не удалось обновить данные клиента")

        return result

    return update_profile_data_by_phone_number


def get_update_loan_close_date(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[str, date], HistorySchema]:
    def update_loan_close_date(loan_id: str, close_date: date) -> HistorySchema:
        return update_history_close(
            db=histories, loan_id=loan_id, close_date=close_date
        )

    return update_loan_close_date
