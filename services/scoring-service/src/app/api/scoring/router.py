from collections.abc import Callable, Coroutine
from logging import getLogger
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status

from src.app.api.scoring.domain.schema import (
    ClientScoringResult,
    PioneerClientScoringRequest,
    RepeaterClientScoringRequest,
    ScoringDecisionType,
)
from src.app.api.scoring.domain.schema import History as HistorySchema
from src.app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.scoring.domain.schema import Product as ProductSchema
from src.app.api.scoring.domain.schema import UserData as UserDataSchema
from src.app.api.scoring.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.scoring.domain.scoring_rules import (
    ScoringRule,
    get_pioneer_scoring_rule,
    get_repeater_scoring_rule,
)
from src.app.api.scoring.domain.service import (
    get_check_client_is_pioneer,
    get_get_client_profile_and_history_by_number,
    get_pioneer_decision_resolver,
    get_repeater_decision_resolver,
    get_score_product_pioneer,
    get_score_product_repeater,
)

logger = getLogger(__name__)

router = APIRouter(prefix="/api/scoring", tags=["Scoring"])


@router.post("/pioneer", response_model=ClientScoringResult)
async def post_get_pioneer_client_scoring(
    client_scoring_data: PioneerClientScoringRequest,
    scoring_rule_pioneer: Annotated[ScoringRule, Depends(get_pioneer_scoring_rule)],
    check_client_is_pioneer: Annotated[
        Callable[[PhoneNumberSchema, str], bool],
        Depends(get_check_client_is_pioneer),
    ],
    pioneer_decision_resolver: Annotated[
        Callable[
            [ProductSchema | None, UserDataCreateSchema, str],
            Coroutine[Any, Any, ScoringDecisionType],
        ],
        Depends(get_pioneer_decision_resolver),
    ],
) -> ClientScoringResult:
    """
    Cкоринг pioneer клиента и выбор лучшего доступного продукта из переданных.
    Сохранение в сервис данных профиля и продукта при успешном выборе.

    Returns:
        Решение о выдаче кредита клиенту и выбранный продукт (при наличии).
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
    decision = await pioneer_decision_resolver(
        product,
        client_scoring_data.user_data,
        endpoint_data,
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
            [ProductSchema | None, int, PhoneNumberSchema, str],
            Coroutine[Any, Any, ScoringDecisionType],
        ],
        Depends(get_repeater_decision_resolver),
    ],
) -> ClientScoringResult:
    """
    Скоринг repeater клиента и выбор лучшего доступного продукта из переданных.
    Сохранение в сервис данных обновленного профиля клиента и выбранного продукта.

    Returns:
        Решение о выдаче кредита клиенту и выбранный продукт (при наличии).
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
    decision = await repeater_decision_resolver(
        product,
        client_profile.id,
        client_scoring_data.phone_number,
        endpoint_data,
    )

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504
