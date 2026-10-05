from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException

from .schema import (
    ClientScoringResult,
    PioneerClientScoringRequest,
    RepeaterClientScoringRequest,
    ScoringDecisionType,
)
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema
from .schema import UserData as UserDataSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .service import (
    ScoringRule,
    get_get_client_by_number,
    get_get_score_product_pioneer,
    get_get_score_product_repeater,
    get_pioneer_decision_resolver,
    get_pioneer_scoring_rule,
    get_repeater_decision_resolver,
    get_repeater_scoring_rule,
)

router = APIRouter(prefix="/api/scoring", tags=["Scoring"])


@router.post("/pioneer", response_model=ClientScoringResult)
async def post_get_pioneer_client_scoring(
    client_scoring_data: PioneerClientScoringRequest,
    scoring_rule_pioneer: Annotated[ScoringRule, Depends(get_pioneer_scoring_rule)],
    get_score_product_pioneer: Annotated[
        Callable[[list[ProductSchema], int | None], ProductSchema | None],
        Depends(get_get_score_product_pioneer),
    ],
    pioneer_decision_resolver: Annotated[
        Callable[[ProductSchema | None, UserDataCreateSchema], ScoringDecisionType],
        Depends(get_pioneer_decision_resolver),
    ],
) -> ClientScoringResult:
    # Оценка клиента
    score = scoring_rule_pioneer.get_score(client_scoring_data.user_data)
    # Выбор продукта из списка на основе оценки
    product = get_score_product_pioneer(client_scoring_data.products, score)
    # Определение решения и сохранение клиента в базу при успехе
    decision = pioneer_decision_resolver(product, client_scoring_data.user_data)

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504


@router.post("/repeater", response_model=ClientScoringResult)
async def post_get_repeater_client_scoring(
    client_scoring_data: RepeaterClientScoringRequest,
    get_client_by_number: Annotated[
        Callable[[PhoneNumberSchema], UserDataSchema | None],
        Depends(get_get_client_by_number),
    ],
    scoring_rule_repeater: Annotated[ScoringRule, Depends(get_repeater_scoring_rule)],
    get_score_product_repeater: Annotated[
        Callable[[list[ProductSchema], int | None, int], ProductSchema | None],
        Depends(get_get_score_product_repeater),
    ],
    repeater_decision_resolver: Annotated[
        Callable[[ProductSchema | None, int], ScoringDecisionType],
        Depends(get_repeater_decision_resolver),
    ],
) -> ClientScoringResult:
    # Получение данных клиента
    client = get_client_by_number(client_scoring_data.phone_number)
    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Клиент с указанным номером телефона не найден в списке repeater",  # noqa: RUF001
        )

    # Оценка клиента
    score = scoring_rule_repeater.get_score(client)
    # Выбор продукта из списка на основе оценки
    product = get_score_product_repeater(client_scoring_data.products, score, client.id)
    # Определение решения и сохранение выбранного продукта в базу при успехе
    decision = repeater_decision_resolver(product, client.id)

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504
