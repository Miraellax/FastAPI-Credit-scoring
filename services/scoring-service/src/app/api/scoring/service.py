import abc
from collections.abc import Callable
from datetime import date, timedelta
from typing import Annotated, override

from fastapi import Depends

from ...database import get_db_clients_connection, get_db_histories_connection
from .dao import (
    get_client_data_by_number,
    get_history_by_owner_id,
    post_client,
    post_history,
)
from .models import Client as ClientModel
from .models import History as HistoryModel
from .schema import EmploymentType, ProductStatuses, ScoringDecisionType
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataBase as UserDataBaseSchema
from .schema import UserDataCreate as UserDataCreateSchema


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
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[ProductSchema | None, UserDataCreateSchema], ScoringDecisionType]:
    def pioneer_decision_resolver(
        product: ProductSchema | None, client_data: UserDataCreateSchema
    ) -> ScoringDecisionType:
        if product is not None:
            # Сохранение клиента при успешно выбранном продукте
            post_client(db=clients, client=client_data)
            return ScoringDecisionType.ACCEPTED

        return ScoringDecisionType.REJECTED

    return pioneer_decision_resolver


def get_get_client_by_number(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[PhoneNumberSchema], UserDataSchema | None]:
    def get_client_by_number(phone_number: PhoneNumberSchema) -> UserDataSchema | None:
        return get_client_data_by_number(db=clients, phone_number=phone_number)

    return get_client_by_number


def check_client_history_is_clear(db: list[HistoryModel], client_id: int) -> bool:
    client_history = get_history_by_owner_id(db=db, client_id=client_id)

    for history in client_history:
        # Кредит открыт
        if history.status is ProductStatuses.OPEN:
            return False
        # Кредит закрыт, но дата закрытия позже ожидаемой
        if history.close_date is not None and (
            history.close_date > history.issue_date + timedelta(history.term_days)
        ):
            return False
    # Нет просроченных и незакрытых кредитов
    return True


def get_get_score_product_repeater(
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[list[ProductSchema], int | None, int], ProductSchema | None]:
    def get_score_product_repeater(
        products: list[ProductSchema], score: int | None, client_id: int
    ) -> ProductSchema | None:
        # Проверка наличия незакрытых/просроченных кредитов
        if check_client_history_is_clear(histories, client_id) is False:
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
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[[ProductSchema | None, int], ScoringDecisionType]:
    def repeater_decision_resolver(
        product: ProductSchema | None, client_id: int
    ) -> ScoringDecisionType:
        if product is not None:
            # Сохранение продукта в историю при успешно выбранном продукте
            history = HistoryCreateSchema(
                owner_id=client_id,
                product_name=product.name,
                amount=product.max_amount,
                issue_date=date.today(),  # noqa: DTZ011
                term_days=product.term_days,
                status=ProductStatuses.OPEN,
                close_date=None,
            )
            post_history(db=histories, history=history)
            return ScoringDecisionType.ACCEPTED

        return ScoringDecisionType.REJECTED

    return repeater_decision_resolver
