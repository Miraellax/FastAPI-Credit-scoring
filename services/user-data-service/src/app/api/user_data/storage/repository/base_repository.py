from abc import abstractmethod
from datetime import date

from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import UserDataCreate as UserDataCreateSchema


class ProfileRepository:
    """
    Базовый класс репозитория для клиентов.
    """

    @abstractmethod
    async def get_profile_data_by_phone(self, phone: str) -> UserDataSchema | None:
        """
        Получение данных профиля клиента по номеру телефона.
        """

    @abstractmethod
    async def post_profile(self, profile: UserDataCreateSchema) -> UserDataSchema:
        """
        Сохранение профиля клиента.
        """

    @abstractmethod
    async def update_profile(self, profile: UserDataSchema) -> UserDataSchema | None:
        """
        Обновление данных профиля клиента.
        """


class HistoryRepository:
    """
    Базовый класс репозитория для кредитных историй.
    """

    @abstractmethod
    async def get_history_by_id(self, loan_id: str) -> HistorySchema | None:
        """
        Получение данных записи кредитной истории по id записи.
        """

    @abstractmethod
    async def get_history_by_owner_id(self, profile_id: int) -> list[HistorySchema]:
        """
        Получение всех записей кредитной истории клиента по id его профиля.
        """

    @abstractmethod
    async def post_history(self, history: HistoryCreateSchema) -> HistorySchema:
        """
        Сохранение записи кредитной истории.
        """

    @abstractmethod
    async def update_history_set_status_to_closed(
        self, loan_id: str, close_date: date
    ) -> HistorySchema:
        """
        Обновление статуса кредитной истории на `closed` с указанием даты закрытия.

        Args:
            close_date (date): Дата закрытия кредита в формате "YYYY-MM-DD".
        """
