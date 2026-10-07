from collections.abc import Callable
from typing import Annotated

from fastapi import APIRouter, Depends

from .schema import ClientScoringRequest, ClientScoringResult, ScoringDecisionType
from .schema import Product as ProductSchema
from .schema import UserDataCreate as UserDataCreateSchema
from .service import (
    ScoringRule,
    get_get_score_product,
    get_pioneer_decision_resolver,
    get_pioneer_scoring_rule,
)

router = APIRouter(prefix="/api/scoring", tags=["Scoring"])


@router.post("/pioneer", response_model=ClientScoringResult)
async def post_get_pioneer_client_scoring(
    client_scoring_data: ClientScoringRequest,
    scoring_rule: Annotated[ScoringRule, Depends(get_pioneer_scoring_rule)],
    get_score_product: Annotated[
        Callable[[list[ProductSchema], int | None], ProductSchema | None],
        Depends(get_get_score_product),
    ],
    pioneer_decision_resolver: Annotated[
        Callable[[ProductSchema | None, UserDataCreateSchema], ScoringDecisionType],
        Depends(get_pioneer_decision_resolver),
    ],
) -> ClientScoringResult:
    # Оценка клиента
    score = scoring_rule.get_score(client_scoring_data.user_data)
    # Выбор продукта из списка на основе оценки
    product = get_score_product(client_scoring_data.products, score)
    # Определение решения и сохранение клиента в базу при успехе
    decision = pioneer_decision_resolver(product, client_scoring_data.user_data)

    result = ClientScoringResult(decision=decision, product=product)

    return result  # noqa: RET504
