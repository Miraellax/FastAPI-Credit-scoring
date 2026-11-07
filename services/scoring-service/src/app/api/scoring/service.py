import abc
from collections.abc import Callable, Sequence
from datetime import UTC, date, datetime, timedelta
from typing import Annotated, override

from fastapi import Depends

from ...database import get_db_clients_connection, get_db_histories_connection
from .dao import (
    get_client_data_by_phone,
    get_history_by_owner_id,
    post_client,
    post_history,
)
from .models import Client as ClientModel
from .models import History as HistoryModel
from .schema import EmploymentType, ProductStatuses, ScoringDecisionType
from .schema import History as HistorySchema
from .schema import HistoryBase as HistoryBaseSchema
from .schema import HistoryCreate as HistoryCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataBase as UserDataBaseSchema
from .schema import UserDataCreate as UserDataCreateSchema


class ScoringRule(abc.ABC):
    """
    Базовое правило для вычисления скоринга клиента
    по данным профиля или кредитной истории

    Возвращает int значение скоринга по правилу (get_score) или None в случае отказа
    """

    @abc.abstractmethod
    def get_score(
        self,
        client_data: UserDataBaseSchema | None,
        history_data: Sequence[HistoryBaseSchema] | None,
    ) -> int | None:
        pass


class ScoringRuleAgePioneer(ScoringRule):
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
    histories: Annotated[list[HistoryModel], Depends(get_db_histories_connection)],
) -> Callable[
    [PhoneNumberSchema], tuple[UserDataSchema | None, list[HistorySchema] | None]
]:
    def get_client_by_number(
        phone_number: PhoneNumberSchema,
    ) -> tuple[UserDataSchema | None, list[HistorySchema] | None]:
        client_data = get_client_data_by_phone(
            db=clients, phone=phone_number.phone_number
        )
        client_history = None

        if client_data is not None:
            client_history = get_history_by_owner_id(
                db=histories, client_id=client_data.id
            )

        return client_data, client_history

    return get_client_by_number


def check_client_history_is_clear(
    client_history: Sequence[HistorySchema] | None,
) -> bool:
    if client_history is None or len(client_history) == 0:
        # История пуста
        return True

    # Сортировка кредитов по дате, сначала новые
    client_history = list(client_history)
    client_history.sort(key=lambda x: x.issue_date, reverse=True)

    # Последний кредит открыт более 180 дней
    if client_history[0].status is ProductStatuses.OPEN and (
        client_history[0].issue_date + timedelta(days=180) < datetime.now(tz=UTC).date()
    ):
        return False

    for history in client_history:
        # Кредит закрыт, но дата закрытия позже ожидаемой (просрочен)
        if history.close_date is not None and (
            history.close_date > history.issue_date + timedelta(history.term_days)
        ):
            return False
    # Нет просроченных кредитов и последний взятый не старше 180 дней
    return True


def get_get_score_product_repeater() -> Callable[
    [list[ProductSchema], int | None, Sequence[HistorySchema] | None],
    ProductSchema | None,
]:
    def get_score_product_repeater(
        products: list[ProductSchema],
        score: int | None,
        client_history: Sequence[HistorySchema] | None,
    ) -> ProductSchema | None:
        # Проверка наличия незакрытых/просроченных кредитов
        if check_client_history_is_clear(client_history) is False:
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
