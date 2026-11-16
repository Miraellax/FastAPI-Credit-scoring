from collections.abc import Callable
from datetime import date
from typing import Annotated

from fastapi import Depends, status

from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.user_data.domain.schema import HistoryEditable as HistoryEditableSchema
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.user_data.domain.schema import (
    UserDataEditable as UserDataEditableSchema,
)
from src.app.api.user_data.storage.repository import (
    get_client_repository,
    get_history_repository,
)
from src.app.api.user_data.storage.repository.base_repository import (
    ClientRepository,
    HistoryRepository,
)


def get_get_client_by_phone(
    clients_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[[PhoneNumberSchema], UserDataSchema | None]:
    """
    Разрешение зависимостей для метода получения данных клиента по номеру телефона.

    Returns:
        Метод получения данных клиента по номеру телефона.
    """

    def get_client_by_phone(phone_number: PhoneNumberSchema) -> UserDataSchema | None:
        """
        Получение данных профиля клиента по номеру телефона.
        """
        return clients_repository.get_client_data_by_phone(
            phone=phone_number.phone_number
        )

    return get_client_by_phone


def get_get_client_history(
    history_repository: Annotated[HistoryRepository, Depends(get_history_repository)],
) -> Callable[[int], list[HistorySchema]]:
    """
    Метод с разрешением зависимостей для получения кредитной истории клиента.

    Returns:
        Метод получения кредитной истории клиента.
    """

    def get_client_history(client_id: int) -> list[HistorySchema]:
        """
        Получение кредитной истории клиента по его id.
        """
        return history_repository.get_history_by_owner_id(client_id=client_id)

    return get_client_history


def get_update_profile_data_by_phone(
    clients_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[[UserDataEditableSchema, PhoneNumberSchema], UserDataSchema | None]:
    """
    Разрешение зависимостей для метода обновления профиля клиента по номеру телефона.

    Returns:
        Метод для обновления данных профиля клиента в БД.
    """

    def update_profile_data_by_phone(
        profile: UserDataEditableSchema, phone_number: PhoneNumberSchema
    ) -> UserDataSchema | None:
        """
        Обновление изменяемых данных профиля клиента в БД по номеру телефона.
        """
        old_client = clients_repository.get_client_data_by_phone(
            phone=phone_number.phone_number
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
            result = clients_repository.update_client(client=client)
        except Exception as err:
            raise Exception(f"Не удалось обновить данные клиента: {err}") from err

        return result

    return update_profile_data_by_phone


def post_profile_data(
    client_repository: ClientRepository,
    profile: UserDataEditableSchema,
    phone_number: PhoneNumberSchema,
) -> UserDataSchema:
    """
    Сохранение профиля клиента.
    """
    client = UserDataCreateSchema(
        age=profile.age,
        monthly_income=profile.monthly_income,
        employment_type=profile.employment_type,
        has_property=profile.has_property,
        phone=phone_number,
    )
    return client_repository.post_client(client=client)


def post_history_data(
    history_repository: HistoryRepository, owner_id: int, loan_data: HistorySchema
) -> HistorySchema:
    """
    Сохранение кредитной истории.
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
    return history_repository.post_history(history=history)


def get_create_profile_and_history(
    history_repository: Annotated[HistoryRepository, Depends(get_history_repository)],
    client_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[
    [PhoneNumberSchema, UserDataEditableSchema | None, HistorySchema | None],
    tuple[UserDataSchema, HistorySchema | None],
]:
    """
    Разрешение зависимостей для метода сохранения профиля \
        и записи кредитной истории клиента.

    Returns:
        Метод сохранения профиля клиента и записи его кредитной истории.
    """

    def create_profile_and_history(
        phone: PhoneNumberSchema,
        profile: UserDataEditableSchema | None,
        loan_entry: HistorySchema | None,
    ) -> tuple[UserDataSchema, HistorySchema | None]:
        """
        Метод сохранения профиля клиента и записи его кредитной истории.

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
            new_client = post_profile_data(client_repository, profile, phone)
            new_history = None
        except Exception as err:
            raise Exception(f"Не удалось создать профиль клиента: {err}") from err
        # Сохранение переданной истории в БД
        if loan_entry is not None:
            try:
                new_history = post_history_data(
                    history_repository, new_client.id, loan_entry
                )
            except Exception as err:
                raise Exception(
                    f"Не удалось создать запись кредитной истории: {err}"
                ) from err

        return new_client, new_history

    return create_profile_and_history


def update_loan_set_status_to_closed(
    history_repository: HistoryRepository, loan_id: str | None, close_date: date | None
) -> HistorySchema:
    """
    Обновление статуса кредитной истории на "closed" с указанием даты закрытия.
    """
    if loan_id is None:
        raise ValueError("Не указан loan_id кредитной истории")
    if close_date is None:
        raise ValueError("Не указана дата закрытия кредита")

    return history_repository.update_history_set_status_to_closed(
        loan_id=loan_id, close_date=close_date
    )


def get_create_or_update_history_data(
    history_repository: Annotated[HistoryRepository, Depends(get_history_repository)],
) -> Callable[[HistorySchema | HistoryEditableSchema, int], tuple[int, HistorySchema]]:
    """
    Разрешение зависимостей для метода создания или обновления записи кредитной истории.

    Returns:
        Метод для поиска записи кредитной истории в БД и ее создания/обновления.
    """

    def get_create_or_update_history_data(
        loan_entry: HistorySchema | HistoryEditableSchema, owner_id: int
    ) -> tuple[int, HistorySchema]:
        """
        Поиск записи кредитной истории и ее создание/обновление.

        Returns:
            Код ответа запроса, созданная/обновленная кредитная история.
        """
        # Проверка существования кредитной истории
        loan_exists_check = history_repository.get_history_by_id(loan_entry.loan_id)

        # Обновление статуса существующей кредитной истории
        if loan_exists_check:
            new_history = update_loan_set_status_to_closed(
                history_repository,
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
        new_history = post_history_data(history_repository, owner_id, loan_entry)
        return (status.HTTP_201_CREATED, new_history)

    return get_create_or_update_history_data
