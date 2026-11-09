import abc
import logging
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from typing import Annotated, override

import yaml
from fastapi import Depends, HTTPException, status
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from ..storage.dao import (
    get_client_data_by_phone,
    post_client_and_history,
    post_history,
)
from .schema import EmploymentType, ProductStatuses, ScoringDecisionType, Settings
from .schema import History as HistorySchema
from .schema import HistoryBase as HistoryBaseSchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataBase as UserDataBaseSchema
from .schema import UserDataCreate as UserDataCreateSchema

logger = logging.getLogger(__name__)


def get_data_service_config() -> Settings:
    """
    Чтение файла конфигурации с параметрами сервиса данных и \
        настройками подключения к нему \
        (количество попыток и время ожидания запроса).

    Returns:
        Settings: Схема конфигурации с параметрами и настройками.
    """
    with open("config.yaml") as stream:
        config = yaml.safe_load(stream)
        return Settings(
            base_url=config["data_service"]["base_url"],
            timeout=config["data_service"]["timeout"],
            retries_max_attempts=config["data_service"]["retries"]["max_attempts"],
            retries_delay=config["data_service"]["retries"]["delay"],
        )


def get_user_data_session(
    settings: Annotated[Settings, Depends(get_data_service_config)],
) -> Session:
    """
    Получение подключения к сервису данных для выполнения запросов к нему.

    Args:
        settings (Annotated[Settings, Depends): Схема конфигурации с параметрами \
            сервиса данных и настройками подключения к нему.

    Returns:
        Session: Сессия подключения к сервису данных.
    """
    session = Session()
    retry = Retry(
        total=settings.retries_max_attempts,
        backoff_factor=settings.retries_delay,
        status_forcelist=[408, 500, 502, 503, 504],
    )
    session.mount(prefix=settings.base_url, adapter=HTTPAdapter(max_retries=retry))

    return session


class ScoringRule(abc.ABC):
    """
    Базовое правило для вычисления скоринга клиента \
        по данным профиля или кредитной истории.

    Args:
        abc (_type_): _description_
    """

    @abc.abstractmethod
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        """
        Определение баллов скоринга или отказа по описанному правилу.
        Правило вычисляет скоринг по данным профиля клиента или по его \
            кредитной истории \
            (соответствующий объект данных должен передаваться как не None).

        Args:
            client_data (UserDataBaseSchema | None): Данные профиля клиента.
            history_data (Sequence[HistoryBaseSchema] | None): Список данных кредитной \
                истории клиента.

        Returns:
            int | None: Числовое значение скоринга по правилу или None в случае отказа.
        """


class ScoringRuleAgePioneer(ScoringRule):
    """
    Правило скоринга для возраста pioneer клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.age <= 25:  # 18-25
            return 1
        if client_data.age <= 40:  # 26-40
            return 3
        return 2  # 41+


class ScoringRuleAgeRepeater(ScoringRule):
    """
    Правило скоринга для возраста repeater клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.age <= 20:
            return 0
        if client_data.age <= 25:  # 21-25
            return 1
        if client_data.age <= 40:  # 26-40
            return 3
        return 2  # 41+


class ScoringRuleAgeRejection(ScoringRule):
    """
    Правило определения отказа по возрасту для pioneer клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.age < 18:  # 0-17
            return None
        return 0  # >= 18


class ScoringRuleMonthlyIncome(ScoringRule):
    """
    Правило скоринга для ежемесячного дохода pioneer клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.monthly_income <= 29999:  # 10 000-29 999
            return 1
        if client_data.monthly_income <= 49999:  # 30 000-49 999
            return 2
        return 3  # 50 000


class ScoringRuleMonthlyIncomeRejection(ScoringRule):
    """
    Правило отказа по ежемесячному доходу для pioneer клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.monthly_income < 10000:  # < 10 000
            return None
        return 0  # >= 10 000


class ScoringRuleEmploymentType(ScoringRule):
    """
    Правило скоринга для типа занятости клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.employment_type is EmploymentType.FREELANCE:
            return 1
        return 3  # Fulltime


class ScoringRuleEmploymentTypeRejection(ScoringRule):
    """
    Правило отказа для типа занятости клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.employment_type is EmploymentType.UNEMPLOYED:
            return None
        return 0  # Unemployed / Fulltime


class ScoringRuleProperty(ScoringRule):
    """
    Правило скоринга для наличия недвижимости у клиента.

    Raises:
        ValueError: Не переданы данные клиента для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            raise ValueError("Не переданы данные клиента для скоринга")

        if client_data.has_property:
            return 2
        return 0


class ScoringRuleCreditHistoryAmount(ScoringRule):
    """
    Правило скоринга для проверки максимальной суммы кредита в истории клиента.

    Raises:
        ValueError: Не переданы данные кредитной истории для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if history_data is None:
            raise ValueError("Не переданы данные кредитной истории для скоринга")

        if len(history_data) == 0:
            return 0

        last_history = sorted(history_data, key=lambda x: x.issue_date, reverse=True)[0]

        if last_history.amount <= 49999:  # 0-49 999
            return 1
        if last_history.amount <= 99999:  # 50 000-99 999
            return 2
        return 3  # 100 000+


class ScoringRuleCreditHistoryAge(ScoringRule):
    """
    Правило скоринга для проверки возраста первого кредита в истории клиента.

    Raises:
        ValueError: Не переданы данные кредитной истории для скоринга.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if history_data is None:
            raise ValueError("Не переданы данные кредитной истории для скоринга")

        if len(history_data) == 0:
            return 0

        first_history = sorted(history_data, key=lambda x: x.issue_date, reverse=True)[
            -1
        ]

        # старше 1 года
        if (first_history.issue_date + timedelta(days=365)) < datetime.now(
            tz=UTC
        ).date():
            return 3
        return 0  # <= 1 года


class ScoringRuleSum(ScoringRule):
    """
    Правило для вычисления и суммирования переданных при создании правил скоринга.
    Если одно из правил вернет отказ (None), то сумма вернет автоматический отказ \
        без вычисления последующих правил.
    """

    def __init__(self, rules: list[ScoringRule]):
        self._rules = rules

    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        score = 0
        for rule in self._rules:
            result = rule.get_score(client_data=client_data, history_data=history_data)
            if result is None:
                return None
            score += result
        return score


def get_pioneer_scoring_rule() -> ScoringRule:
    """
    Получение правила с набором правил для вычисления скоринга pioneer клиента:
        - отказ по возрасту
        - отказ по ежемесячному доходу
        - отказ по типу занятости
        - оценка возраста
        - оценка ежемесячного дохода
        - оценка типа занятости
        - оценка недвижимости

    Returns:
        ScoringRule: Правило для вычисления скоринга pioneer клиента.
    """
    return ScoringRuleSum(
        rules=[
            ScoringRuleAgeRejection(),
            ScoringRuleMonthlyIncomeRejection(),
            ScoringRuleEmploymentTypeRejection(),
            ScoringRuleAgePioneer(),
            ScoringRuleMonthlyIncome(),
            ScoringRuleEmploymentType(),
            ScoringRuleProperty(),
        ]
    )


def get_repeater_scoring_rule() -> ScoringRule:
    """
    Получение правила с набором правил для вычисления скоринга repeater клиента:
        - отказ по возрасту
        - оценка возраста
        - оценка ежемесячного дохода
        - оценка типа занятости
        - оценка недвижимости
        - оценка максимальной суммы кредита в истории
        - оценка возраста первого кредита в истории

    Returns:
        ScoringRule: Правило для вычисления скоринга repeater клиента.
    """
    return ScoringRuleSum(
        rules=[
            ScoringRuleAgeRejection(),
            ScoringRuleAgeRepeater(),
            ScoringRuleMonthlyIncome(),
            ScoringRuleEmploymentType(),
            ScoringRuleProperty(),
            ScoringRuleCreditHistoryAmount(),
            ScoringRuleCreditHistoryAge(),
        ]
    )


def get_score_product_pioneer(
    products: list[ProductSchema], score: int | None
) -> ProductSchema | None:
    """
    Выбор лучшего продукта для pioneer клиента из списка переданных \
        на основе значения скоринга клиента.

    Args:
        products (list[ProductSchema]): Список продуктов.
        score (int | None): Значение скоринга клиента.

    Returns:
        ProductSchema | None: Выбранный продукт или None при отсутствии.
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
    user_data_settings: Annotated[Settings, Depends(get_data_service_config)],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[[ProductSchema | None, UserDataCreateSchema, str], ScoringDecisionType]:
    """
    Метод с разрешением зависимостей для определения решения по скорингу pioneer \
        клиента - принятие/отказ по выдаче кредита c сохранением клиента и продукта \
        при принятии.

    Args:
        user_data_settings (Annotated[Settings, Depends): Настройки подключения \
            к сервису данных.
        user_data_session (Annotated[Session, Depends): Сессия подключения \
            к сервису данных.

    Returns:
        Callable[[ProductSchema | None, UserDataCreateSchema, str], \
            ScoringDecisionType]: \
            Метод определения решения по скорингу repeater клиента.
    """

    def pioneer_decision_resolver(
        product: ProductSchema | None,
        client_data: UserDataCreateSchema,
        endpoint_data: str,
    ) -> ScoringDecisionType:
        """
        Определение решения по скорингу pioneer клиента - \
        принятие/отказ по выдаче кредита c сохранением клиента и продукта при принятии.

        Args:
            product (ProductSchema | None): Схема выбранного продукта.
            client_data (UserDataCreateSchema): Данные профиля клиента.
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Raises:
            HTTPException: Не удалось сохранить данные клиента.

        Returns:
            ScoringDecisionType: Результат скоринга - решение принят/отказано и \
                выбранный продукт (при наличии).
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
            response_code = post_client_and_history(
                client=client_data,
                history=history,
                settings=user_data_settings,
                session=user_data_session,
                endpoint_data=endpoint_data,
            )
            if response_code != status.HTTP_201_CREATED:
                status_code = status.HTTP_502_BAD_GATEWAY
                msg = "Не удалось сохранить данные клиента"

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
    user_data_settings: Annotated[Settings, Depends(get_data_service_config)],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[[PhoneNumberSchema, str], bool]:
    """
    Метод с разрешением зависимостей для определения статуса клиента - pioneer/repeater.

    Args:
        user_data_settings (Annotated[Settings, Depends): Настройки подключения \
            к сервису данных.
        user_data_session (Annotated[Session, Depends): Сессия подключения \
            к сервису данных.

    Returns:
        Callable[[PhoneNumberSchema, str], bool]: Метод определения статуса \
            клиента - pioneer/repeater.
    """

    def check_client_is_pioneer(
        phone_number: PhoneNumberSchema, endpoint_data: str
    ) -> bool:
        """
        Определение статуса клиента (pioneer/repeater) проверкой наличия клиента \
            в сервисе данных.

        Args:
            phone_number (PhoneNumberSchema): Номер телефона.
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Raises:
            HTTPException: Возникли проблемы при получении данных клиента

        Returns:
            bool: True, если клиент pioneer, иначе False.
        """
        response_code, _, _ = get_client_data_by_phone(
            phone_number=phone_number.phone_number,
            settings=user_data_settings,
            session=user_data_session,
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
    user_data_settings: Annotated[Settings, Depends(get_data_service_config)],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[[PhoneNumberSchema, str], tuple[UserDataSchema, list[HistorySchema]]]:
    """
    Метод с разрешением зависимостей для получения данных профиля и \
        кредитной истории repeater клиента.

    Args:
        user_data_settings (Annotated[Settings, Depends): Настройки подключения \
            к сервису данных.
        user_data_session (Annotated[Session, Depends): Сессия подключения \
            к сервису данных.

    Returns:
        Callable[[PhoneNumberSchema, str], tuple[UserDataSchema, \
            list[HistorySchema]]]: Метод получения данных профиля и \
            кредитной истории repeater клиента.
    """

    def get_client_profile_and_history_by_number(
        phone_number: PhoneNumberSchema, endpoint_data: str
    ) -> tuple[UserDataSchema, list[HistorySchema]]:
        """
        Получение данных профиля и кредитной истории repeater клиента.

        Args:
            phone_number (PhoneNumberSchema): Номер телефона.
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Raises:
            HTTPException: Пользователь с номером ... не найден.
            HTTPException: Данные кредитной истории пользователя с номером ... \
                не найдены.

        Returns:
            tuple[UserDataSchema, list[HistorySchema]]: Данные профиля, \
                список кредитной истории клиента.
        """
        response_code, client_profile, client_history = get_client_data_by_phone(
            phone_number=phone_number.phone_number,
            settings=user_data_settings,
            session=user_data_session,
            endpoint_data=endpoint_data,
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
    Проверка истории клиента для скоринга.

    Args:
        client_history (list[HistorySchema]): Список кредитной истории.

    Returns:
        bool: True - история чиста, False - имеются открытые более 180 дней \
            или просроченные кредиты.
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

    Args:
        products (list[ProductSchema]): Список продуктов.
        score (int | None): Значение скоринга клиента.

    Returns:
        ProductSchema | None: Выбранный продукт или None при отсутствии.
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
    user_data_settings: Annotated[Settings, Depends(get_data_service_config)],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[[ProductSchema | None, int, PhoneNumberSchema, str], ScoringDecisionType]:
    """
    Метод с разрешением зависимостей для определения решения по скорингу repeater \
        клиента - принятие/отказ по выдаче кредита c сохранением клиента и продукта \
        при принятии.

    Args:
        user_data_settings (Annotated[Settings, Depends): Настройки подключения \
            к сервису данных.
        user_data_session (Annotated[Session, Depends): Сессия подключения \
            к сервису данных.

    Returns:
        Callable[[ProductSchema | None, int, \
            PhoneNumberSchema, str], ScoringDecisionType]: \
                Метод определения решения по скорингу repeater клиента.
    """

    def repeater_decision_resolver(
        product: ProductSchema | None,
        client_id: int,
        phone_number: PhoneNumberSchema,
        endpoint_data: str,
    ) -> ScoringDecisionType:
        """
        Определение решения по скорингу repeater клиента - \
        принятие/отказ по выдаче кредита c сохранением клиента и продукта при принятии.

        Args:
            product (ProductSchema | None): Схема выбранного продукта.
            client_id (int): Идентификатор профиля клиента.
            phone_number (PhoneNumberSchema): Номер телефона клиента.
            endpoint_data (str): Путь эндпоинта для логирования ошибок.

        Raises:
            HTTPException: Не удалось сохранить данные клиента.

        Returns:
            ScoringDecisionType: Результат скоринга - решение принят/отказано и \
                выбранный продукт (при наличии).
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
            response_code = post_history(
                phone_number=phone_number,
                history=history,
                settings=user_data_settings,
                session=user_data_session,
                endpoint_data=endpoint_data,
            )
            if response_code != status.HTTP_201_CREATED:
                status_code = status.HTTP_502_BAD_GATEWAY
                msg = "Не удалось сохранить данные клиента"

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
