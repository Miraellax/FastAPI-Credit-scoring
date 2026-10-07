import abc
from collections.abc import Callable
from typing import Annotated, override

from fastapi import Depends

from ...database import get_db_pioneer_clients_connection
from .dao import post_pioneer_client
from .models import PioneerClient as PioneerClientModel
from .schema import EmploymentType, ScoringDecisionType
from .schema import Product as ProductSchema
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
        if data.age < 18:  # 0-17
            return None
        if data.age <= 25:  # 18-25
            return 1
        if data.age <= 40:  # 26-40
            return 3
        return 2  # 41+


class ScoringRuleMonthlyIncome(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.monthly_income < 10000:  # < 10 000
            return None
        if data.monthly_income <= 29999:  # 10 000-29 999
            return 1
        if data.monthly_income <= 49999:  # 30 000-49 999
            return 2
        return 3  # 50 000


class ScoringRuleEmploymentType(ScoringRule):
    @override
    def get_score(self, data: UserDataBaseSchema) -> int | None:
        if data.employment_type is EmploymentType.UNEMPLOYED:
            return None
        if data.employment_type is EmploymentType.FREELANCE:
            return 1
        return 3  # Fulltime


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
            ScoringRuleAge(),
            ScoringRuleMonthlyIncome(),
            ScoringRuleEmploymentType(),
            ScoringRuleProperty(),
        ]
    )


def get_get_score_product() -> Callable[
    [list[ProductSchema], int | None], ProductSchema | None
]:
    def get_score_product(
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

    return get_score_product


def get_pioneer_decision_resolver(
    pioneer_clients: Annotated[
        list[PioneerClientModel], Depends(get_db_pioneer_clients_connection)
    ],
) -> Callable[[ProductSchema | None, UserDataCreateSchema], ScoringDecisionType]:
    def pioneer_decision_resolver(
        product: ProductSchema | None, client_data: UserDataCreateSchema
    ) -> ScoringDecisionType:
        if product is not None:
            # Сохранение клиента при успешно выбранном продукте
            post_pioneer_client(db=pioneer_clients, client=client_data)
            return ScoringDecisionType.ACCEPTED

        return ScoringDecisionType.REJECTED

    return pioneer_decision_resolver
