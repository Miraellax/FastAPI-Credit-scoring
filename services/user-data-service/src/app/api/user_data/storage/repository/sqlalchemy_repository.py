from datetime import date
from logging import getLogger

from src.app.api.user_data.domain.schema import EmploymentType, ProductStatuses
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.user_data.storage.models import Client as ClientModel
from src.app.api.user_data.storage.models import History as HistoryModel
from src.app.api.user_data.storage.repository.base_repository import (
    ClientRepository,
    HistoryRepository,
)

logger = getLogger(__name__)


class SQLAlchemyClientRepository(ClientRepository):
    """
    Класс репозитория для клиентов, работающий с SQLAlchemy и PostgreSQL.
    """

    def __init__(self, db: list[ClientModel]):
        self.db = db

    def get_client_data_by_phone(self, phone: str) -> UserDataSchema | None:
        """
        Получение данных профиля клиента по номеру телефона.
        """
        for client in self.db:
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

    def post_client(self, client: UserDataCreateSchema) -> UserDataSchema:
        """
        Сохранение профиля клиента.
        """
        for _client in self.db:
            if _client.phone == client.phone.phone_number:
                raise KeyError(
                    f"Клиент с номером {client.phone.phone_number} \
                                уже существует"
                )

        client_model = ClientModel(
            id=max([c.id for c in self.db], default=-1) + 1,
            phone=client.phone.phone_number,
            age=client.age,
            monthly_income=client.monthly_income,
            employment_type=client.employment_type.value,
            has_property=client.has_property,
        )

        self.db.append(client_model)
        return UserDataSchema(
            id=client_model.id,
            phone=PhoneNumberSchema(phone_number=client_model.phone),
            age=client_model.age,
            monthly_income=client_model.monthly_income,
            employment_type=EmploymentType(client_model.employment_type),
            has_property=client_model.has_property,
        )

    def update_client(self, client: UserDataSchema) -> UserDataSchema | None:
        """
        Обновление данных профиля клиента.
        """
        client_model = ClientModel(
            id=client.id,
            phone=client.phone.phone_number,
            age=client.age,
            monthly_income=client.monthly_income,
            employment_type=client.employment_type.value,
            has_property=client.has_property,
        )
        for _client in self.db:
            if _client.id == client_model.id:
                self.db.remove(_client)
                self.db.append(client_model)
                return UserDataSchema(
                    id=client_model.id,
                    phone=PhoneNumberSchema(phone_number=client_model.phone),
                    age=client_model.age,
                    monthly_income=client_model.monthly_income,
                    employment_type=EmploymentType(client_model.employment_type),
                    has_property=client_model.has_property,
                )
        raise KeyError(f"Клиент с id {client.id} не найден")


class SQLAlchemyHistoryRepository(HistoryRepository):
    """
    Класс репозитория для кредитных историй, работающий с SQLalchemy и PostgreSQL.
    """

    def __init__(self, db: list[HistoryModel]):
        self.db = db

    def get_history_by_id(self, loan_id: str) -> HistorySchema | None:
        """
        Получение данных записи кредитной истории по id записи.
        """
        for history in (HistorySchema.model_validate(history) for history in self.db):
            if history.loan_id == loan_id:
                return history
        return None

    def get_history_by_owner_id(self, client_id: int) -> list[HistorySchema]:
        """
        Получение всех записей кредитной истории клиента по id его профиля.
        """
        result = []
        for history in (HistorySchema.model_validate(history) for history in self.db):
            if history.owner_id == client_id:
                result.append(history)

        return result

    def post_history(self, history: HistoryCreateSchema) -> HistorySchema:
        """
        Сохранение записи кредитной истории.
        """
        for _history in self.db:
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

        self.db.append(history_model)
        return HistorySchema.model_validate(history_model)

    def update_history_set_status_to_closed(
        self, loan_id: str, close_date: date
    ) -> HistorySchema:
        """
        Обновление статуса кредитной истории на `closed` с указанием даты закрытия.

        Args:
            close_date (date): Дата закрытия кредита в формате "YYYY-MM-DD".
        """
        for _history in self.db:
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
                self.db.remove(_history)
                self.db.append(history_model)
                return HistorySchema.model_validate(history_model)
        raise KeyError(f"Запись с id {loan_id} не найдена")
