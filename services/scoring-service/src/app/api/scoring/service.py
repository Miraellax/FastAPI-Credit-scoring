import abc
import datetime
import logging
from collections.abc import Callable, Coroutine
from datetime import timedelta
from typing import Annotated, Any, override

import yaml
from fastapi import Depends, HTTPException, status
from requests import Session
from requests.adapters import HTTPAdapter
from urllib3 import Retry

from ...kafka_producer import KafkaProducer, get_kafka_config
from .dao import get_client_data_by_number, post_client_and_history, post_history
from .schema import (
    EmploymentType,
    KafkaSettings,
    ProductStatuses,
    ScoringDecisionType,
    Settings,
)
from .schema import History as HistorySchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataBase as UserDataBaseSchema
from .schema import UserDataCreate as UserDataCreateSchema

logger = logging.getLogger(__name__)


def get_data_service_config() -> Settings:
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
    Базовое правило для вычисления скоринга клиента

    Возвращает значение скоринга по правилу (get_score) или None в случае отказа
    """

    @abc.abstractmethod
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        pass


class ScoringRuleAge(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.age <= 25:  # 18-25
            return 1
        if data.age <= 40:  # 26-40
            return 3
        return 2  # 41+


class ScoringRuleAgeRejection(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.age < 18:  # 0-17
            return None
        return 0  # >= 18


class ScoringRuleMonthlyIncome(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.monthly_income <= 29999:  # 10 000-29 999
            return 1
        if data.monthly_income <= 49999:  # 30 000-49 999
            return 2
        return 3  # 50 000


class ScoringRuleMonthlyIncomeRejection(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.monthly_income < 10000:  # < 10 000
            return None
        return 0  # >= 10 000


class ScoringRuleEmploymentType(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.employment_type is EmploymentType.FREELANCE:
            return 1
        return 3  # Fulltime


class ScoringRuleEmploymentTypeRejection(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.employment_type is EmploymentType.UNEMPLOYED:
            return None
        return 0  # Unemployed / Fulltime


class ScoringRuleProperty(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.has_property:
            return 2
        return 0


class ScoringRuleSum(ScoringRule):
    def __init__(self, rules: list[ScoringRule]):
        self._rules = rules

    def get_score(self, data: UserDataBaseSchema) -> int | None:
        score = 0
        for rule in self._rules:
            result = rule.get_score(data)
            if result is None:
                return None
            score += result
        return score


def get_pioneer_scoring_rule() -> ScoringRule:
    return ScoringRuleSum(
        rules=[
            ScoringRuleAgeRejection(),
            ScoringRuleMonthlyIncomeRejection(),
            ScoringRuleEmploymentTypeRejection(),
            ScoringRuleAge(),
            ScoringRuleMonthlyIncome(),
            ScoringRuleEmploymentType(),
            ScoringRuleProperty(),
        ]
    )


def get_repeater_scoring_rule() -> ScoringRule:
    return ScoringRuleSum(
        rules=[
            ScoringRuleAgeRejection(),
            ScoringRuleAge(),
            ScoringRuleMonthlyIncome(),
            ScoringRuleEmploymentType(),
            ScoringRuleProperty(),
        ]
    )


def get_get_score_product_pioneer() -> Callable[
    [list[ProductSchema], int | None], ProductSchema | None
]:
    def get_score_product_pioneer(
        products: list[ProductSchema], score: int | None
    ) -> ProductSchema | None:
        if score is None or score <= 4:  # Отказ
            return None
        if (
            prod := next(
                (prod for prod in products if prod.name == "ConsumerLoan"), None
            )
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

    return get_score_product_pioneer


def get_pioneer_decision_resolver(
    kafka_config: Annotated[KafkaSettings, Depends(get_kafka_config)],
) -> Callable[
    [ProductSchema | None, UserDataCreateSchema, str, KafkaProducer],
    Coroutine[Any, Any, ScoringDecisionType],
]:
    async def pioneer_decision_resolver(
        product: ProductSchema | None,
        client_data: UserDataCreateSchema,
        endpoint_data: str,
        kafka_producer: KafkaProducer,
    ) -> ScoringDecisionType:
        if product is not None:
            # owner_id определяется при загрузке клиента в БД
            loan_id = (
                f"loan_{client_data.phone.phone_number}_"
                + f"{datetime.datetime.now(tz=datetime.UTC).strftime('%Y%m%d%H%M%S')}"
            )
            history = HistoryCreateSchema(
                loan_id=loan_id,
                owner_id=-1,
                product_name=product.name,
                amount=product.max_amount,
                issue_date=datetime.datetime.now(tz=datetime.UTC).date(),
                term_days=product.term_days,
                status=ProductStatuses.OPEN,
                close_date=None,
            )
            # Сохранение клиента и продукта при успешно выбранном продукте
            response_code = await post_client_and_history(
                client=client_data,
                history=history,
                endpoint_data=endpoint_data,
                kafka_producer=kafka_producer,
                kafka_config=kafka_config,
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
    user_data_settings: Annotated[Settings, Depends(get_data_service_config)],
    user_data_session: Annotated[Session, Depends(get_user_data_session)],
) -> Callable[[PhoneNumberSchema, str], bool]:
    def check_client_is_pioneer(
        phone_number: PhoneNumberSchema, endpoint_data: str
    ) -> bool:
        response_code, _, _ = get_client_data_by_number(
            phone_number=phone_number.phone_number,
            settings=user_data_settings,
            session=user_data_session,
            endpoint_data=endpoint_data,
        )
        if response_code == status.HTTP_404_NOT_FOUND:
            return True
        if response_code == status.HTTP_200_OK:
            return False

        msg = (
            "Произошла ошибка при получении данных клиента, "
            + f"response_code={response_code}"
        )
        logger.error(
            f"{endpoint_data} phone_number={phone_number.phone_number} "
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
    def get_client_profile_and_history_by_number(
        phone_number: PhoneNumberSchema, endpoint_data: str
    ) -> tuple[UserDataSchema, list[HistorySchema]]:
        response_code, client_profile, client_history = get_client_data_by_number(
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
    for history in client_history:
        # Кредит открыт
        if history.status is ProductStatuses.OPEN:
            return False
        # Кредит закрыт, но дата закрытия позже ожидаемой
        # или открытый кредит старше 180 дней
        if (
            history.close_date is not None
            and (history.close_date > history.issue_date + timedelta(history.term_days))
        ) or (
            history.issue_date + timedelta(days=180)
            < datetime.datetime.now(tz=datetime.UTC).date()
        ):
            return False
    # Нет просроченных и незакрытых кредитов
    return True


def get_get_score_product_repeater() -> Callable[
    [list[ProductSchema], int | None, list[HistorySchema]], ProductSchema | None
]:
    def get_score_product_repeater(
        products: list[ProductSchema], score: int | None, history: list[HistorySchema]
    ) -> ProductSchema | None:
        # Проверка наличия незакрытых/просроченных кредитов
        if check_client_history_is_clear(history) is False:
            return None

        # Проверка доступности продуктов по оценке клиента
        if score is None or score <= 5:  # Отказ
            return None
        if (
            prod := next(
                (prod for prod in products if prod.name == "PrimeCredit"), None
            )
        ) is not None and score >= 10:  # PrimeCredit
            return prod
        if (
            prod := next(
                (prod for prod in products if prod.name == "AdvantagePlus"), None
            )
        ) is not None and score >= 8:  # AdvantagePlus
            return prod
        if (
            prod := next(
                (prod for prod in products if prod.name == "LoyaltyLoan"), None
            )
        ) is not None and score >= 6:  # LoyaltyLoan
            return prod
        return None  # Нет подходящих продуктов в списке

    return get_score_product_repeater


def get_repeater_decision_resolver(
    kafka_config: Annotated[KafkaSettings, Depends(get_kafka_config)],
) -> Callable[
    [ProductSchema | None, int, PhoneNumberSchema, str, KafkaProducer],
    Coroutine[Any, Any, ScoringDecisionType],
]:
    async def repeater_decision_resolver(
        product: ProductSchema | None,
        client_id: int,
        phone_number: PhoneNumberSchema,
        endpoint_data: str,
        kafka_producer: KafkaProducer,
    ) -> ScoringDecisionType:
        if product is not None:
            # Сохранение продукта в историю при успешно выбранном продукте
            loan_id = (
                f"loan_{phone_number.phone_number}_"
                + f"{datetime.datetime.now(tz=datetime.UTC).strftime('%Y%m%d%H%M%S')}"
            )
            history = HistoryCreateSchema(
                loan_id=loan_id,
                owner_id=client_id,
                product_name=product.name,
                amount=product.max_amount,
                issue_date=datetime.datetime.now(tz=datetime.UTC).date(),
                term_days=product.term_days,
                status=ProductStatuses.OPEN,
                close_date=None,
            )
            response_code = await post_history(
                phone_number=phone_number,
                history=history,
                kafka_producer=kafka_producer,
                kafka_config=kafka_config,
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
