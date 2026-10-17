import logging
from collections.abc import Callable, Coroutine
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Request, status

from ...kafka_producer import KafkaProducer
from .schema import (
    ClientScoringResult,
    PioneerClientScoringRequest,
    RepeaterClientScoringRequest,
    ScoringDecisionType,
)
from .schema import History as HistorySchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .service import (
    ScoringRule,
    get_check_client_is_pioneer,
    get_get_client_profile_and_history_by_number,
    get_get_score_product_pioneer,
    get_get_score_product_repeater,
    get_pioneer_decision_resolver,
    get_pioneer_scoring_rule,
    get_repeater_decision_resolver,
    get_repeater_scoring_rule,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/scoring", tags=["Scoring"])


@router.post("/pioneer", response_model=ClientScoringResult)
async def post_get_pioneer_client_scoring(
    request: Request,
    client_scoring_data: PioneerClientScoringRequest,
    scoring_rule_pioneer: Annotated[ScoringRule, Depends(get_pioneer_scoring_rule)],
    get_score_product_pioneer: Annotated[
        Callable[[list[ProductSchema], int | None], ProductSchema | None],
        Depends(get_get_score_product_pioneer),
    ],
    pioneer_decision_resolver: Annotated[
        Callable[
            [ProductSchema | None, UserDataCreateSchema, str, KafkaProducer],
            Coroutine[Any, Any, ScoringDecisionType],
        ],
        Depends(get_pioneer_decision_resolver),
    ],
    check_client_is_pioneer: Annotated[
        Callable[[PhoneNumberSchema, str], bool],
        Depends(get_check_client_is_pioneer),
    ],
) -> ClientScoringResult:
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
    score = scoring_rule_pioneer.get_score(client_scoring_data.user_data)
    # Выбор продукта из списка на основе оценки
    product = get_score_product_pioneer(client_scoring_data.products, score)
    # Определение решения и сохранение клиента в базу при успехе
    decision = await pioneer_decision_resolver(
        product,
        client_scoring_data.user_data,
        endpoint_data,
        request.app.state.kafka_producer,
    )

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504


@router.post("/repeater", response_model=ClientScoringResult)
async def post_get_repeater_client_scoring(
    request: Request,
    client_scoring_data: RepeaterClientScoringRequest,
    get_client_data_by_number: Annotated[
        Callable[[PhoneNumberSchema, str], tuple[UserDataSchema, list[HistorySchema]]],
        Depends(get_get_client_profile_and_history_by_number),
    ],
    scoring_rule_repeater: Annotated[ScoringRule, Depends(get_repeater_scoring_rule)],
    get_score_product_repeater: Annotated[
        Callable[
            [list[ProductSchema], int | None, list[HistorySchema]], ProductSchema | None
        ],
        Depends(get_get_score_product_repeater),
    ],
    repeater_decision_resolver: Annotated[
        Callable[
            [ProductSchema | None, int, PhoneNumberSchema, str, KafkaProducer],
            Coroutine[Any, Any, ScoringDecisionType],
        ],
        Depends(get_repeater_decision_resolver),
    ],
) -> ClientScoringResult:
    endpoint_data = "POST api/scoring/repeater"

    # Получение данных клиента
    client_profile, client_history = get_client_data_by_number(
        client_scoring_data.phone_number, endpoint_data
    )

    # Оценка клиента
    score = scoring_rule_repeater.get_score(client_profile)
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
        request.app.state.kafka_producer,
    )

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504
