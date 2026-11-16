from collections.abc import Callable, Coroutine
from datetime import UTC, datetime, timedelta
from logging import getLogger
from typing import Annotated, Any

from fastapi import Depends, HTTPException, status

from src.app.api.scoring.domain.schema import History as HistorySchema
from src.app.api.scoring.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.scoring.domain.schema import Product as ProductSchema
from src.app.api.scoring.domain.schema import (
    ProductStatuses,
    ScoringDecisionType,
)
from src.app.api.scoring.domain.schema import UserData as UserDataSchema
from src.app.api.scoring.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.scoring.storage.repository import get_client_repository
from src.app.api.scoring.storage.repository.base_repository import ClientRepository

logger = getLogger(__name__)


def get_score_product_pioneer(
    products: list[ProductSchema], score: int | None
) -> ProductSchema | None:
    """
    Выбор лучшего продукта для pioneer клиента на основе значения скоринга клиента.

    Returns:
        Выбранный продукт или None при отсутствии.
    """
    if score is None or score <= 4:  # Отказ
        return None
    if (
        prod := next((prod for prod in products if prod.name == "ConsumerLoan"), None)
    ) is not None and score >= 9:  # ConsumerLoan
        return prod
    if (
        prod := next((prod for prod in products if prod.name == "QuickMoney"), None)
    ) is not None and score >= 7:  # QuickMoney
        return prod
    if (
        prod := next((prod for prod in products if prod.name == "MicroLoan"), None)
    ) is not None and score >= 5:  # MicroLoan
        return prod
    return None  # Нет подходящих продуктов в списке


def get_pioneer_decision_resolver(
    client_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[
    [ProductSchema | None, UserDataCreateSchema, str],
    Coroutine[Any, Any, ScoringDecisionType],
]:
    """
    Разрешение зависимостей для метода определения решения по скорингу pioneer клиента.

    Returns:
        Метод определения статуса клиента.
    """

    async def pioneer_decision_resolver(
        product: ProductSchema | None,
        client_data: UserDataCreateSchema,
        endpoint_data: str,
    ) -> ScoringDecisionType:
        """
        Определение решения по скорингу pioneer клиента.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        if product is not None:
            # owner_id определяется при загрузке клиента в БД
            loan_id = (
                f"loan_{client_data.phone.phone_number}_"
                + f"{datetime.now(tz=UTC).strftime('%Y%m%d%H%M%S')}"
            )
            history = HistoryCreateSchema(
                loan_id=loan_id,
                owner_id=-1,
                product_name=product.name,
                amount=product.max_amount,
                issue_date=datetime.now(tz=UTC).date(),
                term_days=product.term_days,
                status=ProductStatuses.OPEN,
                close_date=None,
            )
            # Сохранение клиента и продукта при успешно выбранном продукте
            response_code = await client_repository.post_client_and_history(
                client=client_data, history=history, endpoint_data=endpoint_data
            )
            if (
                response_code != status.HTTP_201_CREATED
                and response_code != status.HTTP_200_OK
            ):
                status_code = status.HTTP_502_BAD_GATEWAY
                msg = (
                    "Не удалось сохранить данные клиента, "
                    + f"response_code={response_code}"
                )

                logger.error(
                    f"{endpoint_data} phone_number={client_data.phone.phone_number} "
                    + f"status={status_code} msg={msg}"
                )
                raise HTTPException(
                    status_code=status_code,
                    detail=msg,
                )
            return ScoringDecisionType.ACCEPTED

        return ScoringDecisionType.REJECTED

    return pioneer_decision_resolver


def get_check_client_is_pioneer(
    client_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[[PhoneNumberSchema, str], bool]:
    """
    Разрешение зависимостей для метода определения статуса клиента - pioneer/repeater.

    Returns:
        Метод определения статуса клиента.
    """

    def check_client_is_pioneer(
        phone_number: PhoneNumberSchema, endpoint_data: str
    ) -> bool:
        """
        Определение статуса клиента (pioneer/repeater).

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        response_code, _, _ = client_repository.get_client_data_by_phone(
            phone_number=phone_number.phone_number,
            endpoint_data=endpoint_data,
        )
        if response_code == status.HTTP_200_OK:
            return False
        if response_code == status.HTTP_404_NOT_FOUND:
            return True

        msg = (
            "Возникли проблемы при получении данных клиента, код ответа: "
            + f"{response_code}"
        )

        logger.error(
            f"{endpoint_data} phone_number={phone_number.phone_number}"
            + f"status={response_code} msg={msg}"
        )
        raise HTTPException(
            status_code=response_code,
            detail=msg,
        )

    return check_client_is_pioneer


def get_get_client_profile_and_history_by_number(
    client_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[[PhoneNumberSchema, str], tuple[UserDataSchema, list[HistorySchema]]]:
    """
    Разрешение зависимостей для метода получения данных профиля и кредитной истории.

    Returns:
        Метод получения данных профиля и кредитной истории repeater клиента.
    """

    def get_client_profile_and_history_by_number(
        phone_number: PhoneNumberSchema, endpoint_data: str
    ) -> tuple[UserDataSchema, list[HistorySchema]]:
        """
        Получение данных профиля и кредитной истории repeater клиента.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.
        """
        response_code, client_profile, client_history = (
            client_repository.get_client_data_by_phone(
                phone_number=phone_number.phone_number,
                endpoint_data=endpoint_data,
            )
        )
        if response_code == status.HTTP_404_NOT_FOUND or client_profile is None:
            status_code = status.HTTP_404_NOT_FOUND
            msg = f"Пользователь с номером {phone_number.phone_number} не найден"

            logger.error(
                f"{endpoint_data} phone_number={phone_number.phone_number} "
                + f"status={status_code} msg={msg}"
            )
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            )
        if client_history is None:
            status_code = status.HTTP_404_NOT_FOUND
            msg = (
                "Данные кредитной истории пользователя с номером "
                + f"{phone_number.phone_number} не найдены"
            )

            logger.error(
                f"{endpoint_data} phone_number={phone_number.phone_number}"
                + f"status={status_code} msg={msg}"
            )
            raise HTTPException(
                status_code=status_code,
                detail=msg,
            )
        return client_profile, client_history

    return get_client_profile_and_history_by_number


def check_client_history_is_clear(client_history: list[HistorySchema]) -> bool:
    """
    Проверка истории клиента для скоринга на старые/просроченные кредиты.
    """
    for history in client_history:
        # Кредит открыт
        if history.status is ProductStatuses.OPEN:
            return False
        # Кредит закрыт, но дата закрытия позже ожидаемой
        # или открытый кредит старше 180 дней
        if (
            history.close_date is not None
            and (history.close_date > history.issue_date + timedelta(history.term_days))
        ) or (history.issue_date + timedelta(days=180) < datetime.now(tz=UTC).date()):
            return False
    # Нет просроченных кредитов и последний взятый не старше 180 дней
    return True


def get_score_product_repeater(
    products: list[ProductSchema], score: int | None, history: list[HistorySchema]
) -> ProductSchema | None:
    """
    Выбор лучшего продукта для repeater клиента из списка переданных \
        на основе значения скоринга клиента.

    Returns:
        Выбранный продукт или None при отсутствии.
    """
    # Проверка наличия незакрытых/просроченных кредитов
    if check_client_history_is_clear(history) is False:
        return None

    # Проверка доступности продуктов по оценке клиента
    if score is None or score <= 5:  # Отказ
        return None
    if (
        prod := next((prod for prod in products if prod.name == "PrimeCredit"), None)
    ) is not None and score >= 10:  # PrimeCredit
        return prod
    if (
        prod := next((prod for prod in products if prod.name == "AdvantagePlus"), None)
    ) is not None and score >= 8:  # AdvantagePlus
        return prod
    if (
        prod := next((prod for prod in products if prod.name == "LoyaltyLoan"), None)
    ) is not None and score >= 6:  # LoyaltyLoan
        return prod
    return None  # Нет подходящих продуктов в списке


def get_repeater_decision_resolver(
    client_repository: Annotated[ClientRepository, Depends(get_client_repository)],
) -> Callable[
    [ProductSchema | None, int, PhoneNumberSchema, str],
    Coroutine[Any, Any, ScoringDecisionType],
]:
    """
    Разрешение зависимостей для метода определения решения по скорингу repeater клиента.

    Returns:
        Метод определения статуса клиента.
    """

    async def repeater_decision_resolver(
        product: ProductSchema | None,
        client_id: int,
        phone_number: PhoneNumberSchema,
        endpoint_data: str,
    ) -> ScoringDecisionType:
        """
        Определение решения по скорингу repeater клиента.
        При одобрении происходит сохранение профиля клиента и продукта в сервис данных.

        Args:
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Returns:
            Решение по скорингу - принято/отказ.
        """
        if product is not None:
            # Сохранение продукта в историю при успешно выбранном продукте
            loan_id = (
                f"loan_{phone_number.phone_number}_"
                + f"{datetime.now(tz=UTC).strftime('%Y%m%d%H%M%S')}"
            )
            history = HistoryCreateSchema(
                loan_id=loan_id,
                owner_id=client_id,
                product_name=product.name,
                amount=product.max_amount,
                issue_date=datetime.now(tz=UTC).date(),
                term_days=product.term_days,
                status=ProductStatuses.OPEN,
                close_date=None,
            )
            response_code = await client_repository.post_history(
                phone_number=phone_number,
                history=history,
                endpoint_data=endpoint_data,
            )
            if (
                response_code != status.HTTP_201_CREATED
                and response_code != status.HTTP_200_OK
            ):
                status_code = status.HTTP_502_BAD_GATEWAY
                msg = (
                    "Не удалось сохранить данные клиента, "
                    + f"response_code={response_code}"
                )

                logger.error(
                    f"{endpoint_data} phone_number={phone_number.phone_number} "
                    + f"status={status_code} msg={msg}"
                )
                raise HTTPException(
                    status_code=status_code,
                    detail=msg,
                )
            return ScoringDecisionType.ACCEPTED

        return ScoringDecisionType.REJECTED

    return repeater_decision_resolver
