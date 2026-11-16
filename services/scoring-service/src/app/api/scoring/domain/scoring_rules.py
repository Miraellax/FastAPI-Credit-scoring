from abc import ABC, abstractmethod
from collections.abc import Sequence
from datetime import UTC, datetime, timedelta
from enum import IntEnum
from logging import getLogger
from typing import override

from src.app.api.scoring.domain.schema import EmploymentType
from src.app.api.scoring.domain.schema import HistoryBase as HistoryBaseSchema
from src.app.api.scoring.domain.schema import UserDataBase as UserDataBaseSchema

logger = getLogger(__name__)


class PioneerAgeThresholds(IntEnum):
    """
    Верхние границы скоринга возраста pioneer клиента, включительно.
    """

    SCORE_1 = 25  #     18-25
    SCORE_3 = 40  #     26-40
    # SCORE_2           41+


class RepeaterAgeThresholds(IntEnum):
    """
    Верхние границы скоринга возраста repeater клиента, включительно.
    """

    SCORE_0 = 20  #     18-20
    SCORE_1 = 25  #     21-25
    SCORE_3 = 40  #     26-40
    # SCORE_2           41+


class MonthlyIncomeThresholds(IntEnum):
    """
    Верхние границы скоринга ежемесячного дохода клиента, включительно.
    """

    SCORE_1 = 29999  # 10 000-29 999
    SCORE_2 = 49999  # 30 000-49 999
    # SCORE_3          50 000+


class CreditHistoryAmountThresholds(IntEnum):
    """
    Верхние границы скоринга наибольшей стоимости кредита в истории клиента, \
        включительно.
    """

    SCORE_1 = 49999  #       0-49 999
    SCORE_2 = 99999  #  50 000-99 999
    # SCORE_3          100 000+


class RejectionThresholds(IntEnum):
    """
    Верхние границы параметров отказа клиентам, включительно.
    """

    AGE = 17  # 0-17
    MONTHLY_INCOME = 9999  # 0-9 999


class ScoringRule(ABC):
    """
    Базовое правило для скоринга клиента по данным профиля или кредитной истории.

    Args:
        ABC: Базовый абстрактный класс для определения интерфейса ScoringRule.
    """

    @abstractmethod
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        """
        Вычисление скоринга или отказ по данным профиля или кредитной истории.
        Соответствующий объект данных должен передаваться как не None.

        Returns:
            Числовое значение скоринга по правилу или None в случае отказа.
        """


class ScoringRuleAgePioneer(ScoringRule):
    """
    Скоринг по возрасту pioneer клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleAgePioneer: Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.age <= PioneerAgeThresholds.SCORE_1:
            return 1
        if client_data.age <= PioneerAgeThresholds.SCORE_3:
            return 3
        return 2


class ScoringRuleAgeRepeater(ScoringRule):
    """
    Скоринг по возрасту repeater клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleAgeRepeater: Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.age <= RepeaterAgeThresholds.SCORE_0:
            return 0
        if client_data.age <= RepeaterAgeThresholds.SCORE_1:
            return 1
        if client_data.age <= RepeaterAgeThresholds.SCORE_3:
            return 3
        return 2


class ScoringRuleAgeRejection(ScoringRule):
    """
    Отказ по возрасту клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleAgeRejection: Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.age <= RejectionThresholds.AGE:
            return None
        return 0


class ScoringRuleMonthlyIncome(ScoringRule):
    """
    Скоринг по ежемесячному доходу клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleMonthlyIncome: Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.monthly_income <= MonthlyIncomeThresholds.SCORE_1:
            return 1
        if client_data.monthly_income <= MonthlyIncomeThresholds.SCORE_2:
            return 2
        return 3


class ScoringRuleMonthlyIncomeRejection(ScoringRule):
    """
    Отказ по ежемесячному доходу клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleMonthlyIncomeRejection: "
                + "Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.monthly_income <= RejectionThresholds.MONTHLY_INCOME:
            return None
        return 0


class ScoringRuleEmploymentType(ScoringRule):
    """
    Скоринг типа занятости клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleEmploymentType: Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.employment_type is EmploymentType.FREELANCE:
            return 1
        return 3  # Fulltime


class ScoringRuleEmploymentTypeRejection(ScoringRule):
    """
    Отказ по типу занятости клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleEmploymentTypeRejection: "
                + "Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.employment_type is EmploymentType.UNEMPLOYED:
            return None
        return 0  # Unemployed / Fulltime


class ScoringRuleProperty(ScoringRule):
    """
    Скоринг по наличию недвижимости у клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if client_data is None:
            logger.error(
                "ScoringRuleProperty: Не переданы данные клиента для скоринга."
            )
            return None

        if client_data.has_property:
            return 2
        return 0


class ScoringRuleCreditHistoryAmount(ScoringRule):
    """
    Скоринг по максимальной сумме кредита в истории клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if history_data is None:
            logger.error(
                "ScoringRuleCreditHistoryAmount: "
                + "Не переданы данные кредитной истории  для скоринга."
            )
            return None

        if len(history_data) == 0:
            return 0

        last_history = sorted(history_data, key=lambda x: x.issue_date, reverse=True)[0]

        if last_history.amount <= CreditHistoryAmountThresholds.SCORE_1:
            return 1
        if last_history.amount <= CreditHistoryAmountThresholds.SCORE_2:
            return 2
        return 3


class ScoringRuleCreditHistoryAge(ScoringRule):
    """
    Скоринг по возрасту первого кредита в истории клиента.
    """

    @override
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        if history_data is None:
            logger.error(
                "ScoringRuleCreditHistoryAge: "
                + "Не переданы данные кредитной истории  для скоринга."
            )
            return None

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
    Возвращает отказ, если одно из вложенных правил вернет отказ (None).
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
        Правило для вычисления скоринга pioneer клиента.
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
        Правило для вычисления скоринга repeater клиента.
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
