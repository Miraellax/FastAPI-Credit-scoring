import pytest
from datetime import date

from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.service import (
    ScoringRuleAge,
    ScoringRuleEmploymentType,
    ScoringRuleMonthlyIncome,
    ScoringRuleProperty,
    ScoringDecisionType,
    ScoringRuleAgeRejection,
    ScoringRuleMonthlyIncomeRejection,
    ScoringRuleEmploymentTypeRejection,
    get_pioneer_scoring_rule,
    get_get_score_product_pioneer,
    get_pioneer_decision_resolver,
    get_repeater_decision_resolver,
    get_repeater_scoring_rule,
    get_get_score_product_repeater,
    check_client_history_is_clear
)
from app.api.scoring.schema import UserDataBase as UserDataBaseSchema
from app.api.scoring.schema import EmploymentType, ProductStatuses
from app.api.scoring.schema import HistoryCreate as HistoryCreateSchema
from app.api.scoring.models import Product as ProductModel
from app.api.scoring.models import History as HistoryModel
import app.api.scoring.service


@pytest.mark.parametrize(
    "age, expected",
    (   pytest.param(18, 1, id="lower_1"),
        pytest.param(20, 1, id="middle_1"),
        pytest.param(25, 1, id="higher_1"),
        pytest.param(26, 3, id="lower_3"),
        pytest.param(30, 3, id="middle_3"),
        pytest.param(40, 3, id="higher_3"),
        pytest.param(41, 2, id="lower_2"),
        pytest.param(60, 2, id="middle_2"),
    ),
)
def test_scoring_rule_age(age, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleAge().get_score(user_data)

    assert result == expected

@pytest.mark.parametrize(
    "age, expected",
    (
        pytest.param(1, None, id="lower_none"),
        pytest.param(15, None, id="middle_none"),
        pytest.param(17, None, id="higher_none")
    ),
)
def test_scoring_rule_age_rejected(age, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleAgeRejection().get_score(user_data)

    assert result == expected

@pytest.mark.parametrize(
    "monthly_income, expected",
    (
        pytest.param(10000, 1, id="lower_1"),
        pytest.param(25000, 1, id="middle_1"),
        pytest.param(29999, 1, id="higher_1"),
        pytest.param(30000, 2, id="lower_2"),
        pytest.param(35000, 2, id="middle_2"),
        pytest.param(49999, 2, id="higher_2"),
        pytest.param(50000, 3, id="lower_3"),
        pytest.param(60000, 3, id="middle_3"),
    ),
)
def test_scoring_monthly_income(monthly_income, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=monthly_income,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleMonthlyIncome().get_score(user_data)

    assert result == expected

@pytest.mark.parametrize(
    "monthly_income, expected",
    (
        pytest.param(1, None, id="lower_none"),
        pytest.param(5000, None, id="middle_none"),
        pytest.param(9999, None, id="higher_none")
    ),
)
def test_scoring_monthly_income_rejected(monthly_income, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=monthly_income,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleMonthlyIncomeRejection().get_score(user_data)

    assert result == expected

@pytest.mark.parametrize(
    "employment_type, expected",
    (
        pytest.param(EmploymentType.FREELANCE, 1, id="freelance_1"),
        pytest.param(EmploymentType.FULLTIME, 3, id="full_time_3"),
    ),
)
def test_scoring_employment_type(employment_type, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=employment_type,
        has_property=True,
    )

    result = ScoringRuleEmploymentType().get_score(user_data)

    assert result == expected


@pytest.mark.parametrize(
    "employment_type, expected",
    (
        pytest.param(EmploymentType.UNEMPLOYED, None, id="unemployed_none"),
    ),
)
def test_scoring_employment_type_rejected(employment_type, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=employment_type,
        has_property=True,
    )

    result = ScoringRuleEmploymentTypeRejection().get_score(user_data)

    assert result == expected


@pytest.mark.parametrize(
    "has_property, expected",
    (
        pytest.param(True, 2, id="true_2"),
        pytest.param(False, 0, id="false_0"),
    ),
)
def test_scoring_has_property(has_property, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=has_property,
    )

    result = ScoringRuleProperty().get_score(user_data)

    assert result == expected


# Pioneer
@pytest.mark.parametrize(
    "user_data",
    (
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=5,
                monthly_income=10000,
                employment_type=EmploymentType.FREELANCE,
                has_property=True,
            ),
            id="age",
        ),
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=5,
                monthly_income=1,
                employment_type=EmploymentType.FREELANCE,
                has_property=True,
            ),
            id="monthly_income",
        ),
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=20,
                monthly_income=10000,
                employment_type=EmploymentType.UNEMPLOYED,
                has_property=True,
            ),
            id="employment_type",
        ),
    ),
)
def test_pioneer_scoring_rule_sum_none(user_data):
    scoring_sum_rule = get_pioneer_scoring_rule()

    result = scoring_sum_rule.get_score(user_data)

    assert result is None


def test_pioneer_scoring_rule_sum_not_none():
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=100000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    scoring_sum_rule = get_pioneer_scoring_rule()

    result = scoring_sum_rule.get_score(user_data)

    assert result is not None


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
    get_score_product = get_get_score_product_pioneer()

    result = get_score_product(products=available_products, score=score)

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
def test_get_pioneer_score_product_all_products(score, expected, mock_pioneer_product_db):
    get_score_product = get_get_score_product_pioneer()

    result = get_score_product(products=mock_pioneer_product_db, score=score)

    assert result.name == expected


@pytest.mark.parametrize(
    "score",
    (
        pytest.param(None, id="none"),
        pytest.param(4, id="higher_edge"),
    ),
)
def test_get_pioneer_score_product_all_products_rejected(score, mock_pioneer_product_db):
    get_score_product = get_get_score_product_pioneer()

    result = get_score_product(products=mock_pioneer_product_db, score=score)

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
async def test_get_pioneer_decision_resolver(product, expected, get_mock_kafka_settings, monkeypatch):
    async def mock_post_client_and_history(*args, **kwargs):
        return 201
    monkeypatch.setattr(app.api.scoring.service, "post_client_and_history", mock_post_client_and_history)

    client_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.UNEMPLOYED,
        has_property=True,
    )
    pioneer_decision_resolver = get_pioneer_decision_resolver(kafka_config=get_mock_kafka_settings)

    result = await pioneer_decision_resolver(product=product,
                                             client_data=client_data,
                                             endpoint_data=None,
                                             kafka_producer=None)

    assert result is expected


# Repeater
@pytest.mark.parametrize(
    "user_data",
    (
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=5,
                monthly_income=10000,
                employment_type=EmploymentType.FREELANCE,
                has_property=True,
            ),
            id="age",
        ),
    ),
)
def test_repeater_scoring_rule_sum_none(user_data):
    scoring_sum_rule = get_repeater_scoring_rule()

    result = scoring_sum_rule.get_score(user_data)

    assert result is None


@pytest.mark.parametrize(
    "user_data",
    (
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=18,
                monthly_income=10000,
                employment_type=EmploymentType.FREELANCE,
                has_property=True,
            ),
            id="all_good",
        ),
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=20,
                monthly_income=1,
                employment_type=EmploymentType.FREELANCE,
                has_property=True,
            ),
            id="no_monthly_income",
        ),
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=20,
                monthly_income=10000,
                employment_type=EmploymentType.UNEMPLOYED,
                has_property=True,
            ),
            id="unemployed",
        ),
    ),
)
def test_repeater_scoring_rule_sum_not_none(user_data):
    scoring_sum_rule = get_repeater_scoring_rule()

    result = scoring_sum_rule.get_score(user_data)

    assert result is not None

@pytest.mark.parametrize(
    "history, expected",
    (
        pytest.param(HistoryCreateSchema(
                        loan_id="loan_0_0",
                        status=ProductStatuses.OPEN,
                        close_date=None,
                        owner_id=0,
                        product_name="PrimeCredit",
                        amount=1000,
                        issue_date=date(2026, 10, 10),
                        term_days=100,
                    ), False, id="false_opened_credit"),
        pytest.param(HistoryCreateSchema(
                        loan_id="loan_0_0",
                        status=ProductStatuses.CLOSED,
                        close_date=date(2026, 12, 10),
                        owner_id=0,
                        product_name="PrimeCredit",
                        amount=1000,
                        issue_date=date(2026, 10, 10),
                        term_days=10,
                    ), False, id="false_expired_credit"),
        pytest.param(HistoryCreateSchema(
                        loan_id="loan_0_0",
                        status=ProductStatuses.CLOSED,
                        close_date=date(2027, 10, 10),
                        owner_id=0,
                        product_name="PrimeCredit",
                        amount=1000,
                        issue_date=date(2000, 10, 10),
                        term_days=100,
                    ), False, id="false_180_days_old_credit"),
        pytest.param(HistoryCreateSchema(
                        loan_id="loan_0_0",
                        status=ProductStatuses.CLOSED,
                        close_date=date(2026, 10, 15),
                        owner_id=0,
                        product_name="PrimeCredit",
                        amount=1000,
                        issue_date=date(2026, 10, 10),
                        term_days=100,
                    ), True, id="true"),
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
def test_get_repeater_score_product_empty_products(score, expected, monkeypatch):
    available_products = []  # type: ignore[var-annotated]
    get_score_product = get_get_score_product_repeater()

    # В тесте история кредитов пуста - не будет отказа из-за плохой истории
    result = get_score_product(products=available_products, score=score, history=[])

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
def test_get_repeater_score_product_all_products(score, expected, mock_repeater_product_db, monkeypatch):
    get_score_product = get_get_score_product_repeater()

    result = get_score_product(products=mock_repeater_product_db, score=score, history=[])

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
def test_get_repeater_score_product_all_products_rejected(score, client_id, mock_repeater_product_db):
    mock_history = [
        HistoryModel(
            id=0,
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 27),
            term_days=120,
            status=True,
            close_date=None,
        ),
        HistoryModel(
            id=1,
            owner_id=1,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status=False,
            close_date=date(2027, 9, 30),
        )
    ]
    get_score_product = get_get_score_product_repeater()

    result = get_score_product(products=mock_repeater_product_db, score=score, history=mock_history)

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
async def test_get_repeater_decision_resolver(product, expected, get_mock_kafka_settings, monkeypatch):
    async def mock_post_history(*args, **kwargs):
        return 201
    monkeypatch.setattr(app.api.scoring.service, "post_history", mock_post_history)


    repeater_decision_resolver = get_repeater_decision_resolver(kafka_config=get_mock_kafka_settings)

    result = await repeater_decision_resolver(product=product,
                                              client_id=0,
                                              phone_number=PhoneNumberSchema(phone_number="70123456789"),
                                              endpoint_data=None,
                                              kafka_producer=None)

    assert result is expected