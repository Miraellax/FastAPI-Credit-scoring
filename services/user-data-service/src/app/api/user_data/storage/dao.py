from datetime import date

from ..domain.schema import EmploymentType, ProductStatuses
from ..domain.schema import History as HistorySchema
from ..domain.schema import HistoryCreate as HistoryCreateSchema
from ..domain.schema import PhoneNumber as PhoneNumberSchema
from ..domain.schema import UserData as UserDataSchema
from ..domain.schema import UserDataCreate as UserDataCreateSchema
from .models import Client as ClientModel
from .models import History as HistoryModel


def get_client_data_by_phone(
    db: list[ClientModel], phone: str
) -> UserDataSchema | None:
    """
    Получение данных профиля клиента из БД по номеру телефона.

    Args:
        db (list[ClientModel]): Подключение к БД (объект локальной БД).
        phone (str): Номер телефона клиента.

    Returns:
        UserDataSchema | None: Схема профиля, если клиент найден в БД, иначе - None.
    """
    for client in db:
        if client.phone == phone:
            return UserDataSchema(
                id=client.id,
                phone=PhoneNumberSchema(phone_number=phone),
                age=client.age,
                monthly_income=client.monthly_income,
                employment_type=EmploymentType(client.employment_type),
                has_property=client.has_property,
            )
    return None


def post_client(db: list[ClientModel], client: UserDataCreateSchema) -> UserDataSchema:
    """
    Добавление профиля клиента в БД.

    Args:
        db (list[ClientModel]): Подключение к БД (объект локальной БД).
        client (UserDataCreateSchema): Профиль клиента для записи.

    Returns:
        UserDataSchema: Профиль клиента с обновленными после записи полями.
    """
    for _client in db:
        if _client.phone == client.phone.phone_number:
            raise KeyError(
                f"Клиент с номером {client.phone.phone_number} \
                           уже существует"
            )

    client_model = ClientModel(
        id=max([c.id for c in db], default=-1) + 1,
        phone=client.phone.phone_number,
        age=client.age,
        monthly_income=client.monthly_income,
        employment_type=client.employment_type.value,
        has_property=client.has_property,
    )

    db.append(client_model)
    return UserDataSchema(
        id=client_model.id,
        phone=PhoneNumberSchema(phone_number=client_model.phone),
        age=client_model.age,
        monthly_income=client_model.monthly_income,
        employment_type=EmploymentType(client_model.employment_type),
        has_property=client_model.has_property,
    )


def post_history(db: list[HistoryModel], history: HistoryCreateSchema) -> HistorySchema:
    """
    Добавление записи кредитной истории в БД.

    Args:
        db (list[HistoryModel]): Подключение к БД (объект локальной БД).
        history (HistoryCreateSchema): Кредитная история для записи.

    Returns:
        HistorySchema: Кредитная история с обновленными после записи полями.
    """
    for _history in db:
        if _history.loan_id == history.loan_id:
            raise KeyError(f"Запись с id {history.loan_id} уже существует")

    history_model = HistoryModel(
        loan_id=history.loan_id,
        owner_id=history.owner_id,
        product_name=history.product_name,
        amount=history.amount,
        issue_date=history.issue_date,
        term_days=history.term_days,
        status=history.status.value,
        close_date=history.close_date,
    )

    db.append(history_model)
    return HistorySchema.model_validate(history_model)


def get_history_by_owner_id(
    db: list[HistoryModel], client_id: int
) -> list[HistorySchema]:
    """
    Получение всех записей кредитной истории клиента по id его профиля.

    Args:
        db (list[HistoryModel]): Подключение к БД (объект локальной БД).
        client_id (int): Id клиента.

    Returns:
        list[HistorySchema]: Список схем кредитных историй клиента.
    """
    result = []
    for history in (HistorySchema.model_validate(history) for history in db):
        if history.owner_id == client_id:
            result.append(history)

    return result


def get_history_by_id(db: list[HistoryModel], loan_id: str) -> HistorySchema | None:
    """
    Получение данных записи кредитной истории по id записи.

    Args:
        db (list[HistoryModel]): Подключение к БД (объект локальной БД).
        loan_id (str): Id записи кредитной истории.

    Returns:
        HistorySchema | None: Схема записи кредитной истории.
    """
    for history in (HistorySchema.model_validate(history) for history in db):
        if history.loan_id == loan_id:
            return history
    return None


def update_client(
    db: list[ClientModel], client: UserDataSchema
) -> UserDataSchema | None:
    """
    Обновление данных профиля клиента.

    Args:
        db (list[ClientModel]): Подключение к БД (объект локальной БД).
        client (UserDataSchema): Схема данных профиля клиента.

    Raises:
        KeyError: Клиент с указанным id не найден.

    Returns:
        UserDataSchema | None: Профиль клиента с обновленными полями.
    """
    client_model = ClientModel(
        id=client.id,
        phone=client.phone.phone_number,
        age=client.age,
        monthly_income=client.monthly_income,
        employment_type=client.employment_type.value,
        has_property=client.has_property,
    )
    for _client in db:
        if _client.id == client_model.id:
            db.remove(_client)
            db.append(client_model)
            return UserDataSchema(
                id=client_model.id,
                phone=PhoneNumberSchema(phone_number=client_model.phone),
                age=client_model.age,
                monthly_income=client_model.monthly_income,
                employment_type=EmploymentType(client_model.employment_type),
                has_property=client_model.has_property,
            )
    raise KeyError(f"Клиент с id {client.id} не найден")


def update_history_set_status_to_closed(
    db: list[HistoryModel], loan_id: str, close_date: date
) -> HistorySchema:
    """
    Обновление статуса кредитной истории на `closed` с указанием даты закрытия кредита.

    Args:
        db (list[HistoryModel]): Подключение к БД (объект локальной БД).
        loan_id (str): Id кредитной истории.
        close_date (date): Дата закрытия кредита в формате "2020-05-26".

    Raises:
        KeyError: Запись истории с указанным id не найдена.

    Returns:
        HistorySchema: Данные записи кредитной истории с обновленными полями.
    """
    for _history in db:
        if _history.loan_id == loan_id:
            history_model = HistoryModel(
                loan_id=loan_id,
                owner_id=_history.owner_id,
                product_name=_history.product_name,
                amount=_history.amount,
                issue_date=_history.issue_date,
                term_days=_history.term_days,
                status=ProductStatuses.CLOSED.value,
                close_date=close_date,
            )
            HistorySchema.model_validate(history_model)
            db.remove(_history)
            db.append(history_model)
            return HistorySchema.model_validate(history_model)
    raise KeyError(f"Запись с id {loan_id} не найдена")
