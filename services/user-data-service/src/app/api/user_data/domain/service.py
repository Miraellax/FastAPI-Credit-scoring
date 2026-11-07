from collections.abc import Callable
from datetime import date
from typing import Annotated

from fastapi import Depends, status

from ....database import get_db_clients_connection, get_db_histories_connection
from ..storage.dao import (
    get_client_data_by_phone,
    get_history_by_id,
    get_history_by_owner_id,
    post_client,
    post_history,
    update_client,
    update_history_set_status_to_closed,
)
from ..storage.models import Client as ClientModel
from ..storage.models import History as HistoryModel
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import HistoryEditable as HistoryEditableSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .schema import UserDataEditable as UserDataEditableSchema


def get_get_client_by_phone(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[PhoneNumberSchema], UserDataSchema | None]:
    """
    Метод с разрешением зависимостей для получения данных клиента \
        по номеру телефона.

    Args:
        clients (Annotated[list[ClientModel], Depends): Подключение к БД \
            (объект локальной БД).

    Returns:
        Callable[[PhoneNumberSchema], UserDataSchema | None]: Метод получения данных \
            клиента по номеру телефона.
    """

    def get_client_by_phone(phone_number: PhoneNumberSchema) -> UserDataSchema | None:
        """
        Получение данных профиля клиента по номеру телефона.

        Args:
            phone_number (PhoneNumberSchema): Номер телефона клиента.

        Returns:
            UserDataSchema | None: Данные профиля клиента если найден, иначе None.
        """
        return get_client_data_by_phone(db=clients, phone=phone_number.phone_number)

    return get_client_by_phone


def get_get_client_history(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[int], list[HistorySchema]]:
    """
    Метод с разрешением зависимостей для получения кредитной истории клиента.

    Args:
        histories (Annotated[list[HistoryModel], Depends): Подключение к БД \
            (объект локальной БД).

    Returns:
        Callable[[int], list[HistorySchema]]: Метод получения кредитной истории клиента.
    """

    def get_client_history(client_id: int) -> list[HistorySchema]:
        """
        Получение кредитной истории клиента по его id.

        Args:
            client_id (int): Уникальный идентификатор клиента.

        Returns:
            list[HistorySchema]: Список записей кредитной истории клиента.
        """
        return get_history_by_owner_id(db=histories, client_id=client_id)

    return get_client_history


def get_update_profile_data_by_phone(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema | None]:
    """
    Метод с разрешением зависимостей для обновления изменяемых данных \
        профиля клиента в БД по номеру телефона.

    Args:
        clients (Annotated[list[ClientModel], Depends): Подключение к БД \
            (объект локальной БД).

    Returns:
        Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema | None]: \
            Метод для обновления изменяемых данных профиля клиента в БД.
    """

    def update_profile_data_by_phone(
        profile: UserDataEditableSchema, phone_number: PhoneNumberSchema
    ) -> UserDataSchema | None:
        """
        Обновление изменяемых данных профиля клиента в БД по номеру телефона.

        Args:
            profile (UserDataEditableSchema): Данные для обновления профиля.
            phone_number (PhoneNumberSchema): Номер телефона клиента.

        Raises:
            KeyError: Профиль клиента для обновления данных не найден.
            ValueError: Не удалось обновить данные клиента.

        Returns:
            UserDataSchema | None: Схема обновленных данных профиля клиента.
        """
        old_client = get_client_data_by_phone(
            db=clients, phone=phone_number.phone_number
        )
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
        try:
            result = update_client(db=clients, client=client)
        except Exception as err:
            raise Exception(f"Не удалось обновить данные клиента: {err}") from err

        return result

    return update_profile_data_by_phone


def post_profile_data(
    db: list[ClientModel],
    profile: UserDataEditableSchema,
    phone_number: PhoneNumberSchema,
) -> UserDataSchema:
    """
    Запись профиля клиента в БД.

    Args:
        db (list[HistoryModel]): Подключение к БД \
                (объект локальной БД).
        profile (UserDataEditableSchema): Данные профиля клиента.
        phone_number (PhoneNumberSchema): Номер телефона клиента.

    Returns:
        UserDataSchema: Схема созданного профиля клиента.
    """
    client = UserDataCreateSchema(
        age=profile.age,
        monthly_income=profile.monthly_income,
        employment_type=profile.employment_type,
        has_property=profile.has_property,
        phone=phone_number,
    )
    return post_client(db=db, client=client)


def post_history_data(
    db: list[HistoryModel], owner_id: int, loan_data: HistorySchema
) -> HistorySchema:
    """
    Запись кредитной истории в БД.

    Args:
        db (list[HistoryModel): Подключение к БД \
            (объект локальной БД).
        owner_id (int): Уникальный идентификатор владельца истории (id).
        loan_data (HistorySchema): Данные кредитной истории.

    Returns:
        HistorySchema: Схема созданной записи кредитной истории.
    """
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
    return post_history(db=db, history=history)


def get_create_profile_and_history(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[
    [PhoneNumberSchema, UserDataEditableSchema | None, HistorySchema | None],
    tuple[UserDataSchema, HistorySchema | None],
]:
    """
    Метод с разрешением зависимостей для единовременного создания в БД \
        профиля клиента и записи кредитной истории для него.

    Args:
        histories (Annotated[list[HistoryModel], Depends): Подключение к БД \
            (объект локальной БД).
        clients (Annotated[list[ClientModel], Depends): Подключение к БД \
            (объект локальной БД).

    Returns:
        Callable[ [PhoneNumberSchema, UserDataEditableSchema | None, \
            HistorySchema | None], tuple[UserDataSchema, HistorySchema | None], ]: \
                Метод создания профиля клиента и записи кредитной истории в БД.
    """

    def create_profile_and_history(
        phone: PhoneNumberSchema,
        profile: UserDataEditableSchema | None,
        loan_entry: HistorySchema | None,
    ) -> tuple[UserDataSchema, HistorySchema | None]:
        """
        Метод создания профиля клиента и записи кредитной истории в БД.

        Args:
            phone (PhoneNumberSchema): Номер телефона.
            profile (UserDataEditableSchema | None): Данные профиля.
            loan_entry (HistorySchema | None): Данные кредитной истории.

        Raises:
            KeyError: Указанный пользователь не существует - невозможно \
                                    добавить запись кредитной истории.
            ValueError: Не переданы данные для создания профиля и кредитной истории.
            Exception: Не удалось создать профиль клиента
            Exception: Не удалось создать запись кредитной истории

        Returns:
            tuple[UserDataSchema, HistorySchema | None]: _description_
        """
        if profile is None:
            if loan_entry is not None:
                raise KeyError(
                    "Указанный пользователь не существует - невозможно \
                        добавить запись кредитной истории",
                )
            raise ValueError(
                "Не переданы данные для создания профиля и кредитной истории",
            )
        # Сохранение нового пользователя в БД
        try:
            new_client = post_profile_data(clients, profile, phone)
            new_history = None
        except Exception as err:
            raise Exception(f"Не удалось создать профиль клиента: {err}") from err
        # Сохранение переданной истории в БД
        if loan_entry is not None:
            try:
                new_history = post_history_data(histories, new_client.id, loan_entry)
            except Exception as err:
                raise Exception(
                    f"Не удалось создать запись кредитной истории: {err}"
                ) from err

        return new_client, new_history

    return create_profile_and_history


def update_loan_set_status_to_closed(
    histories: list[HistoryModel], loan_id: str | None, close_date: date | None
) -> HistorySchema:
    """
    Обновление статуса кредитной истории на "closed" с указанием даты закрытия.

    Args:
        loan_id (str | None): Уникальный идентификатор кредитной истории.
        close_date (date | None): Дата закрытия кредита в формате "YYYY-MM-DD".

    Raises:
        ValueError: Не указан loan_id кредитной истории.
        ValueError: Не указана дата закрытия кредита.

    Returns:
        HistorySchema: Схема обновленной записи кредитной истории.
    """
    if loan_id is None:
        raise ValueError("Не указан loan_id кредитной истории")
    if close_date is None:
        raise ValueError("Не указана дата закрытия кредита")

    return update_history_set_status_to_closed(
        db=histories, loan_id=loan_id, close_date=close_date
    )


def get_create_or_update_history_data(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[HistorySchema | HistoryEditableSchema, int], tuple[int, HistorySchema]]:
    """
    Метод с разрешением зависимостей для создания или обновления записи \
        кредитной истории в зависимости от ее наличия в БД.

    Args:
        histories (Annotated[list[HistoryModel], Depends): Подключение к БД \
            (объект локальной БД).

    Raises:
            ValueError: Для создания тип объекта истории должен быть \
                            {HistorySchema}, передан: {type(loan_entry)}

    Returns:
        Callable[[HistorySchema, int], tuple[int, HistorySchema]]: Метод для \
            определения существования записи кредитной истории в БД\
                и ее создания/обновления.
    """

    def get_create_or_update_history_data(
        loan_entry: HistorySchema | HistoryEditableSchema, owner_id: int
    ) -> tuple[int, HistorySchema]:
        """
        Определение существования записи кредитной истории в БД\
                        и ее создание/обновление.

        Args:
            loan_entry (HistorySchema): Данные кредитной истории.
            owner_id (int): Id владельца истории.

        Returns:
            tuple[int, HistorySchema]: Код ответа (создание/обновление) и \
                созданная/обновленная кредитная история.
        """
        # Проверка существования кредитной истории
        loan_exists_check = get_history_by_id(histories, loan_entry.loan_id)

        # Обновление статуса существующей кредитной истории
        if loan_exists_check:
            new_history = update_loan_set_status_to_closed(
                histories,
                loan_entry.loan_id,
                loan_entry.close_date,
            )
            return (status.HTTP_200_OK, new_history)

        # Создание новой записи кредитной истории
        if type(loan_entry) is not HistorySchema:
            raise ValueError(
                f"Для создания тип объекта истории должен быть \
                                {HistorySchema}, передан: {type(loan_entry)}"
            )
        new_history = post_history_data(histories, owner_id, loan_entry)
        return (status.HTTP_201_CREATED, new_history)

    return get_create_or_update_history_data
