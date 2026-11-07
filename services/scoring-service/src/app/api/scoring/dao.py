from .models import Client as ClientModel
from .models import History as HistoryModel
from .schema import EmploymentType, ProductStatuses
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema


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
                phone=PhoneNumberSchema(phone_number=client.phone),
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
    client_model = ClientModel(
        id=len(db),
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
    history_model = HistoryModel(
        id=len(db),
        owner_id=history.owner_id,
        product_name=history.product_name,
        amount=history.amount,
        issue_date=history.issue_date,
        term_days=history.term_days,
        status=history.status is ProductStatuses.OPEN,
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
