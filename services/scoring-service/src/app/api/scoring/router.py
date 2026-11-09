import logging
from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status

from .domain.schema import (
    ClientScoringResult,
    PioneerClientScoringRequest,
    RepeaterClientScoringRequest,
    ScoringDecisionType,
)
from .domain.schema import History as HistorySchema
from .domain.schema import PhoneNumber as PhoneNumberSchema
from .domain.schema import Product as ProductSchema
from .domain.schema import UserData as UserDataSchema
from .domain.schema import UserDataCreate as UserDataCreateSchema
from .domain.service import (
    ScoringRule,
    get_check_client_is_pioneer,
    get_get_client_profile_and_history_by_number,
    get_pioneer_decision_resolver,
    get_pioneer_scoring_rule,
    get_repeater_decision_resolver,
    get_repeater_scoring_rule,
    get_score_product_pioneer,
    get_score_product_repeater,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/scoring", tags=["Scoring"])


@router.post("/pioneer", response_model=ClientScoringResult)
async def post_get_pioneer_client_scoring(
    client_scoring_data: PioneerClientScoringRequest,
    scoring_rule_pioneer: Annotated[ScoringRule, Depends(get_pioneer_scoring_rule)],
    pioneer_decision_resolver: Annotated[
        Callable[
            [ProductSchema | None, UserDataCreateSchema, str], ScoringDecisionType
        ],
        Depends(get_pioneer_decision_resolver),
    ],
    check_client_is_pioneer: Annotated[
        Callable[[PhoneNumberSchema, str], bool],
        Depends(get_check_client_is_pioneer),
    ],
) -> ClientScoringResult:
    """
    Выполнение скоринга pioneer клиента и выбор лучшего доступного кредитного продукта \
        из переданных. При успешном выборе происходит сохранение в сервис данных \
            профиля клиента и выбранного продукта (как кредитную историю).

    Args:
        client_scoring_data (PioneerClientScoringRequest): Данные профиля клиента \
            и список продуктов для выбора.
        scoring_rule_pioneer (Annotated[ScoringRule, Depends): Правило скоринга с \
            набором правил для pioneer клиента.
        pioneer_decision_resolver (Annotated[ Callable[ [ProductSchema  |  None, \
            UserDataCreateSchema, str], ScoringDecisionType ], Depends): Метод \
                определения решения скоринга для pioneer клиента \
                    (с разрешением зависимостей).
        check_client_is_pioneer (Annotated[ Callable[[PhoneNumberSchema, str], bool], \
            Depends): Метод проверки pioneer статуса клиента \
                (с разрешением зависимостей).

    Raises:
        HTTPException: Пользователь с номером ... не pioneer.

    Returns:
        ClientScoringResult: Решение о выдаче кредита клиенту (принят/отказано) \
            и выбранный продукт (при наличии).
    """
    endpoint_data = "POST /api/scoring/pioneer"

    # Проверка не существования клиента в БД
    is_pioneer = check_client_is_pioneer(
        client_scoring_data.user_data.phone, endpoint_data
    )
    if not is_pioneer:
        status_code = status.HTTP_400_BAD_REQUEST
        msg = (
            "Пользователь с номером "
            + f"{client_scoring_data.user_data.phone.phone_number} не pioneer"
        )

        logger.error(
            f"{endpoint_data} "
            + f"phone_number={client_scoring_data.user_data.phone.phone_number} "
            + f"status={status_code} msg={msg}"
        )
        raise HTTPException(
            status_code=status_code,
            detail=msg,
        )

    # Оценка клиента
    score = scoring_rule_pioneer.get_score(
        client_data=client_scoring_data.user_data, history_data=None
    )
    # Выбор продукта из списка на основе оценки
    product = get_score_product_pioneer(client_scoring_data.products, score)
    # Определение решения и сохранение клиента в базу при успехе
    decision = pioneer_decision_resolver(
        product, client_scoring_data.user_data, endpoint_data
    )

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504


@router.post("/repeater", response_model=ClientScoringResult)
async def post_get_repeater_client_scoring(
    client_scoring_data: RepeaterClientScoringRequest,
    get_client_data_by_number: Annotated[
        Callable[[PhoneNumberSchema, str], tuple[UserDataSchema, list[HistorySchema]]],
        Depends(get_get_client_profile_and_history_by_number),
    ],
    scoring_rule_repeater: Annotated[ScoringRule, Depends(get_repeater_scoring_rule)],
    repeater_decision_resolver: Annotated[
        Callable[
            [ProductSchema | None, int, PhoneNumberSchema, str], ScoringDecisionType
        ],
        Depends(get_repeater_decision_resolver),
    ],
) -> ClientScoringResult:
    """
    Выполнение скоринга repeater клиента и выбор лучшего доступного кредитного продукта\
     из переданных. При успешном выборе происходит сохранение в сервис данных \
    выбранного продукта (как кредитную историю) для переданного клиента.


    Args:
        client_scoring_data (RepeaterClientScoringRequest): Данные профиля клиента \
            и список продуктов для выбора.
        get_client_data_by_number (Annotated[ Callable[[PhoneNumberSchema, str], \
            tuple[UserDataSchema, list[HistorySchema]]], Depends): Метод получения \
                данных repeater клиента от сервиса данных (с разрешением зависимостей).
        scoring_rule_repeater (Annotated[ScoringRule, Depends): Правило скоринга с \
            набором правил для pioneer клиента.
        repeater_decision_resolver (Annotated[ Callable[ [ProductSchema  |  None, int, \
            PhoneNumberSchema, str], ScoringDecisionType ], Depends): Метод \
                определения решения скоринга для pioneer клиента \
                    (с разрешением зависимостей).

    Returns:
        ClientScoringResult: Решение о выдаче кредита клиенту (принят/отказано) \
            и выбранный продукт (при наличии).
    """
    endpoint_data = "POST api/scoring/repeater"

    # Получение данных клиента
    client_profile, client_history = get_client_data_by_number(
        client_scoring_data.phone_number, endpoint_data
    )

    # Оценка клиента
    score = scoring_rule_repeater.get_score(client_profile, client_history)
    # Выбор продукта из списка на основе оценки
    product = get_score_product_repeater(
        client_scoring_data.products, score, client_history
    )
    # Определение решения и сохранение выбранного продукта в базу при успехе
    decision = repeater_decision_resolver(
        product, client_profile.id, client_scoring_data.phone_number, endpoint_data
    )

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504
