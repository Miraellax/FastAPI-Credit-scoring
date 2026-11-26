from abc import abstractmethod

from src.app.api.scoring.domain.schema import History as HistorySchema
from src.app.api.scoring.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.scoring.domain.schema import UserData as UserDataSchema
from src.app.api.scoring.domain.schema import UserDataCreate as UserDataCreateSchema


class ProfileRepository:
    """
    Базовый класс репозитория для профилей клиентов.
    """

    @abstractmethod
    async def post_profile_and_history(
        self,
        profile: UserDataCreateSchema,
        history: HistoryCreateSchema,
        endpoint_data: str,
    ) -> int:
        """
        Запись данных профиля клиента и его кредитной истории.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Код ответа (201 - успешная запись).
        """

    @abstractmethod
    async def post_history(
        self,
        phone_number: PhoneNumberSchema,
        history: HistoryCreateSchema,
        endpoint_data: str,
    ) -> int:
        """
        Запись кредитной истории для клиента по номеру телефона.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Код ответа от сервера данных (201 - успешная запись)
        """

    @abstractmethod
    def get_client_data_by_phone(
        self, phone_number: str, endpoint_data: str
    ) -> tuple[int, UserDataSchema | None, list[HistorySchema] | None]:
        """
        Получение данных профиля клиента и его кредитной истории.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Статус запроса, профиль клиента, список кредитной истории.
        """
