from datetime import date

from .models import Client as ClientModel
from .models import History as HistoryModel
from .schema import EmploymentType, ProductStatuses
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema


def get_client_data_by_number(
    db: list[ClientModel], phone_number: PhoneNumberSchema
) -> UserDataSchema | None:
    for client in db:
        if client.phone == phone_number.phone_number:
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
    result = []
    for history in (HistorySchema.model_validate(history) for history in db):
        if history.owner_id == client_id:
            result.append(history)

    return result


def get_history_by_id(db: list[HistoryModel], loan_id: str) -> HistorySchema | None:
    for history in (HistorySchema.model_validate(history) for history in db):
        if history.loan_id == loan_id:
            return history
    return None


def update_client(
    db: list[ClientModel], client: UserDataSchema
) -> UserDataSchema | None:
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
    return None


def update_history_close(
    db: list[HistoryModel], loan_id: str, close_date: date
) -> HistorySchema:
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
