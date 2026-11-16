import pytest
from datetime import date

from src.app.api.scoring.domain.schema import (
    PhoneNumber as PhoneNumberSchema,
    ProductStatuses,
)
from src.app.api.scoring.domain.service import (
    ScoringDecisionType,
    get_score_product_pioneer,
    get_pioneer_decision_resolver,
    get_repeater_decision_resolver,
    get_score_product_repeater,
    check_client_history_is_clear,
)
from src.app.api.scoring.domain.schema import UserDataCreate as UserDataCreateSchema
from src.app.api.scoring.domain.schema import EmploymentType, ProductStatuses
from src.app.api.scoring.domain.schema import HistoryCreate as HistoryCreateSchema
from src.app.api.scoring.domain.schema import History as HistorySchema
from src.app.api.scoring.storage.models import Product as ProductModel
from src.app.api.scoring.storage.repository.base_repository import ClientRepository


@pytest.mark.parametrize(
    "score, expected",
    (
        pytest.param(None, None, id="none_rejected"),
        pytest.param(4, None, id="higher_rejected"),
        pytest.param(5, None, id="lower_microloan"),
        pytest.param(7, None, id="lower_quickmoney"),
        pytest.param(9, None, id="lower_consumerloan"),
        pytest.param(10, None, id="middle_consumerloan"),
    ),
)
def test_get_pioneer_score_product_empty_products(score, expected):
    available_products = []  # type: ignore[var-annotated]

    result = get_score_product_pioneer(products=available_products, score=score)

    assert result == expected


@pytest.mark.parametrize(
    "score, expected",
    (
        pytest.param(5, "MicroLoan", id="lower_microloan"),
        pytest.param(7, "QuickMoney", id="lower_quickmoney"),
        pytest.param(9, "ConsumerLoan", id="lower_consumerloan"),
        pytest.param(10, "ConsumerLoan", id="middle_consumerloan"),
    ),
)
def test_get_pioneer_score_product_all_products(
    score, expected, mock_pioneer_product_db
):
    result = get_score_product_pioneer(products=mock_pioneer_product_db, score=score)

    assert result.name == expected


@pytest.mark.parametrize(
    "score",
    (
        pytest.param(None, id="none"),
        pytest.param(4, id="higher_edge"),
    ),
)
def test_get_pioneer_score_product_all_products_rejected(
    score, mock_pioneer_product_db
):
    result = get_score_product_pioneer(products=mock_pioneer_product_db, score=score)

    assert result is None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "product, expected",
    (
        pytest.param(
            ProductModel(
                id=2,
                name="ConsumerLoan",
                max_amount=50000000,
                term_days=90,
                interest_rate_daily=1.5,
            ),
            ScoringDecisionType.ACCEPTED,
            id="accepted",
        ),
        pytest.param(None, ScoringDecisionType.REJECTED, id="rejected"),
    ),
)
async def test_get_pioneer_decision_resolver(
    product, expected, get_mock_kafka_settings, monkeypatch
):
    class MockRepository(ClientRepository):
        async def post_client_and_history(self, *args, **kwargs):
            return 201

    client_data = UserDataCreateSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.UNEMPLOYED,
        has_property=True,
    )
    pioneer_decision_resolver = get_pioneer_decision_resolver(MockRepository())

    result = await pioneer_decision_resolver(
        product=product, client_data=client_data, endpoint_data=None
    )

    assert result is expected


# Repeater
@pytest.mark.parametrize(
    "history, expected",
    (
        pytest.param(
            HistoryCreateSchema(
                loan_id="loan_0_0",
                status=ProductStatuses.OPEN,
                close_date=None,
                owner_id=0,
                product_name="PrimeCredit",
                amount=1000,
                issue_date=date(2026, 10, 10),
                term_days=100,
            ),
            False,
            id="false_opened_credit",
        ),
        pytest.param(
            HistoryCreateSchema(
                loan_id="loan_0_0",
                status=ProductStatuses.CLOSED,
                close_date=date(2026, 12, 10),
                owner_id=0,
                product_name="PrimeCredit",
                amount=1000,
                issue_date=date(2026, 10, 10),
                term_days=10,
            ),
            False,
            id="false_expired_credit",
        ),
        pytest.param(
            HistoryCreateSchema(
                loan_id="loan_0_0",
                status=ProductStatuses.CLOSED,
                close_date=date(2027, 10, 10),
                owner_id=0,
                product_name="PrimeCredit",
                amount=1000,
                issue_date=date(2000, 10, 10),
                term_days=100,
            ),
            False,
            id="false_180_days_old_credit",
        ),
        pytest.param(
            HistoryCreateSchema(
                loan_id="loan_0_0",
                status=ProductStatuses.CLOSED,
                close_date=date(2026, 10, 15),
                owner_id=0,
                product_name="PrimeCredit",
                amount=1000,
                issue_date=date(2026, 10, 10),
                term_days=100,
            ),
            True,
            id="true",
        ),
    ),
)
def test_check_client_history_is_clear(history, expected):
    result = check_client_history_is_clear([history])

    assert result == expected


@pytest.mark.parametrize(
    "score, expected",
    (
        pytest.param(None, None, id="none_rejected"),
        pytest.param(5, None, id="higher_rejected"),
        pytest.param(6, None, id="lower_loyaltyloan"),
        pytest.param(7, None, id="higher_loyaltyloan_"),
        pytest.param(8, None, id="lower_advantageplus"),
        pytest.param(9, None, id="higher_advantageplus"),
        pytest.param(10, None, id="lower_primecredit"),
        pytest.param(12, None, id="middle_primecredit"),
    ),
)
def test_get_repeater_score_product_empty_products(score, expected):
    available_products = []  # type: ignore[var-annotated]

    # В тесте история кредитов пуста - не будет отказа из-за плохой истории
    result = get_score_product_repeater(
        products=available_products, score=score, history=[]
    )

    assert result == expected


@pytest.mark.parametrize(
    "score, expected",
    (
        pytest.param(6, "LoyaltyLoan", id="lower_loyaltyloan"),
        pytest.param(7, "LoyaltyLoan", id="higher_loyaltyloan_"),
        pytest.param(8, "AdvantagePlus", id="lower_advantageplus"),
        pytest.param(9, "AdvantagePlus", id="higher_advantageplus"),
        pytest.param(10, "PrimeCredit", id="lower_primecredit"),
        pytest.param(12, "PrimeCredit", id="middle_primecredit"),
    ),
)
def test_get_repeater_score_product_all_products(
    score, expected, mock_repeater_product_db
):
    result = get_score_product_repeater(
        products=mock_repeater_product_db, score=score, history=[]
    )

    assert result.name == expected


@pytest.mark.parametrize(
    "score, client_id",
    (
        pytest.param(None, -1, id="none"),
        pytest.param(5, -1, id="higher_edge"),
        pytest.param(5, 0, id="history_open_credit"),
        pytest.param(5, 1, id="history_expired_credit"),
    ),
)
def test_get_repeater_score_product_all_products_rejected(
    score, client_id, mock_repeater_product_db
):
    mock_history = [
        HistorySchema(
            loan_id="loan_0_0",
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 27),
            term_days=120,
            status=ProductStatuses.OPEN,
            close_date=None,
        ),
        HistorySchema(
            loan_id="loan_0_1",
            owner_id=1,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status=ProductStatuses.CLOSED,
            close_date=date(2027, 9, 30),
        ),
    ]

    result = get_score_product_repeater(
        products=mock_repeater_product_db, score=score, history=mock_history
    )

    assert result is None


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "product, expected",
    (
        pytest.param(
            ProductModel(
                id=2,
                name="PrimeCredit",
                max_amount=150000,
                term_days=120,
                interest_rate_daily=1.4,
            ),
            ScoringDecisionType.ACCEPTED,
            id="accepted",
        ),
        pytest.param(None, ScoringDecisionType.REJECTED, id="rejected"),
    ),
)
async def test_get_repeater_decision_resolver(
    product, expected, get_mock_kafka_settings, monkeypatch
):
    class MockRepository(ClientRepository):
        async def post_history(self, *args, **kwargs):
            return 201

    repeater_decision_resolver = get_repeater_decision_resolver(MockRepository())

    result = await repeater_decision_resolver(
        product=product,
        client_id=0,
        phone_number=PhoneNumberSchema(phone_number="70123456789"),
        endpoint_data=None,
    )

    assert result is expected
