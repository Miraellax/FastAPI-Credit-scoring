import pytest
from datetime import date, datetime, UTC, timedelta

from app.api.scoring.domain.schema import PhoneNumber as PhoneNumberSchema, ProductStatuses
from app.api.scoring.domain.service import (
    ScoringRuleAgePioneer,
    ScoringRuleAgeRepeater,
    ScoringRuleCreditHistoryAge,
    ScoringRuleCreditHistoryAmount,
    ScoringRuleEmploymentType,
    ScoringRuleMonthlyIncome,
    ScoringRuleProperty,
    ScoringDecisionType,
    ScoringRuleAgeRejection,
    ScoringRuleMonthlyIncomeRejection,
    ScoringRuleEmploymentTypeRejection,
    get_pioneer_scoring_rule,
    get_score_product_pioneer,
    get_pioneer_decision_resolver,
    get_repeater_decision_resolver,
    get_repeater_scoring_rule,
    get_score_product_repeater,
    check_client_history_is_clear
)
from app.api.scoring.domain.schema import UserDataBase as UserDataBaseSchema
from app.api.scoring.domain.schema import EmploymentType, ProductStatuses
from app.api.scoring.domain.schema import HistoryCreate as HistoryCreateSchema
from app.api.scoring.domain.schema import History as HistorySchema
from app.api.scoring.storage.models import Product as ProductModel
from app.api.scoring.storage.models import History as HistoryModel
import app.api.scoring.domain.service


@pytest.mark.parametrize(
    "age, expected",
    (
        pytest.param(1, None, id="lower_none"),
        pytest.param(15, None, id="middle_none"),
        pytest.param(17, None, id="higher_none"),
    ),
)
def test_scoring_rule_age_rejected(age, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleAgeRejection().get_score(
        client_data=user_data, history_data=history_data
    )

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
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=monthly_income,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleMonthlyIncome().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


@pytest.mark.parametrize(
    "monthly_income, expected",
    (
        pytest.param(1, None, id="lower_none"),
        pytest.param(5000, None, id="middle_none"),
        pytest.param(9999, None, id="higher_none"),
    ),
)
def test_scoring_monthly_income_rejected(monthly_income, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=monthly_income,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleMonthlyIncomeRejection().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


@pytest.mark.parametrize(
    "employment_type, expected",
    (
        pytest.param(EmploymentType.FREELANCE, 1, id="freelance_1"),
        pytest.param(EmploymentType.FULLTIME, 3, id="full_time_3"),
    ),
)
def test_scoring_employment_type(employment_type, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=employment_type,
        has_property=True,
    )

    result = ScoringRuleEmploymentType().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


@pytest.mark.parametrize(
    "employment_type, expected",
    (pytest.param(EmploymentType.UNEMPLOYED, None, id="unemployed_none"),),
)
def test_scoring_employment_type_rejected(employment_type, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=employment_type,
        has_property=True,
    )

    result = ScoringRuleEmploymentTypeRejection().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


@pytest.mark.parametrize(
    "has_property, expected",
    (
        pytest.param(True, 2, id="true_2"),
        pytest.param(False, 0, id="false_0"),
    ),
)
def test_scoring_has_property(has_property, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=has_property,
    )

    result = ScoringRuleProperty().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


# Pioneer
@pytest.mark.parametrize(
    "age, expected",
    (
        pytest.param(18, 1, id="lower_1"),
        pytest.param(20, 1, id="middle_1"),
        pytest.param(25, 1, id="higher_1"),
        pytest.param(26, 3, id="lower_3"),
        pytest.param(30, 3, id="middle_3"),
        pytest.param(40, 3, id="higher_3"),
        pytest.param(41, 2, id="lower_2"),
        pytest.param(60, 2, id="middle_2"),
    ),
)
def test_scoring_rule_pioneer_age(age, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleAgePioneer().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


def test_scoring_rule_age_pioneer_error():
    history_data = None
    client_data = None

    with pytest.raises(ValueError):
        ScoringRuleAgeRepeater().get_score(
            client_data=client_data, history_data=history_data
        )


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
    history_data = None
    scoring_sum_rule = get_pioneer_scoring_rule()

    result = scoring_sum_rule.get_score(
        client_data=user_data, history_data=history_data
    )

    assert result is None


def test_pioneer_scoring_rule_sum_not_none():
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=100000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    scoring_sum_rule = get_pioneer_scoring_rule()

    result = scoring_sum_rule.get_score(
        client_data=user_data, history_data=history_data
    )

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
def test_get_pioneer_decision_resolver(product, expected, get_mock_settings, monkeypatch):
    def mock_post_client_and_history(*args, **kwargs):
        return 201
    monkeypatch.setattr(app.api.scoring.domain.service, "post_client_and_history", mock_post_client_and_history)

    client_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.UNEMPLOYED,
        has_property=True,
    )
    pioneer_decision_resolver = get_pioneer_decision_resolver(user_data_settings=get_mock_settings,
                                                              user_data_session=None)

    result = pioneer_decision_resolver(product=product,
                                       client_data=client_data,
                                       endpoint_data=None)

    assert result is expected


# Repeater
@pytest.mark.parametrize(
    "age, expected",
    (
        pytest.param(20, 0, id="higher_0"),
        pytest.param(21, 1, id="lower_1"),
        pytest.param(22, 1, id="middle_1"),
        pytest.param(25, 1, id="higher_1"),
        pytest.param(26, 3, id="lower_3"),
        pytest.param(30, 3, id="middle_3"),
        pytest.param(40, 3, id="higher_3"),
        pytest.param(41, 2, id="lower_2"),
        pytest.param(60, 2, id="middle_2"),
    ),
)
def test_scoring_rule_repeater_age(age, expected):
    history_data = None
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )

    result = ScoringRuleAgeRepeater().get_score(
        client_data=user_data, history_data=history_data
    )

    assert result == expected


def test_scoring_rule_age_repeater_error():
    history_data = None
    client_data = None

    with pytest.raises(ValueError):
        ScoringRuleAgeRepeater().get_score(
            client_data=client_data, history_data=history_data
        )


@pytest.mark.parametrize(
    "history_data_amount, expected",
    (
        pytest.param(49999, 1, id="higher_1"),
        pytest.param(50000, 2, id="lower_2"),
        pytest.param(75000, 2, id="middle_2"),
        pytest.param(99999, 2, id="higher_2"),
        pytest.param(100000, 3, id="lower_3"),
        pytest.param(150000, 3, id="middle_3"),
    ),
)
def test_repeater_scoring_rule_credit_history_amount(history_data_amount, expected):
    history_data = [
        HistorySchema(
            loan_id="loan_0_0",
            owner_id=0,
            product_name="PrimeCredit",
            amount=history_data_amount,
            issue_date=datetime.now(tz=UTC).date() - timedelta(days=185),
            term_days=120,
            status=ProductStatuses.OPEN,
            close_date=None,
        )
    ]
    client_data = None

    result = ScoringRuleCreditHistoryAmount().get_score(
        client_data=client_data, history_data=history_data
    )

    assert result == expected


def test_repeater_scoring_rule_credit_history_amount_0():
    history_data = []  #type: ignore[var-annotated]
    client_data = None

    result = ScoringRuleCreditHistoryAmount().get_score(
        client_data=client_data, history_data=history_data
    )

    assert result == 0


def test_repeater_scoring_rule_credit_history_amount_error():
    history_data = None
    client_data = None

    with pytest.raises(ValueError):
        ScoringRuleCreditHistoryAmount().get_score(
            client_data=client_data, history_data=history_data
        )


@pytest.mark.parametrize(
    "history_data, expected",
    (
        pytest.param([], 0, id="empty_0"),
        pytest.param(
            [
                HistorySchema(
                    loan_id="loan_0_0",
                    owner_id=0,
                    product_name="PrimeCredit",
                    amount=150000,
                    issue_date=datetime.now(tz=UTC).date() - timedelta(days=5),
                    term_days=120,
                    status=ProductStatuses.OPEN,
                    close_date=None,
                )
            ],
            0,
            id="0",
        ),
        pytest.param(
            [
                HistorySchema(
                    loan_id="loan_0_0",
                    owner_id=0,
                    product_name="PrimeCredit",
                    amount=150000,
                    issue_date=datetime.now(tz=UTC).date() - timedelta(days=185),
                    term_days=120,
                    status=ProductStatuses.OPEN,
                    close_date=None,
                )
            ],
            3,
            id="3",
        ),
    ),
)
def test_repeater_scoring_rule_credit_history_age(history_data, expected):
    client_data = None

    result = ScoringRuleCreditHistoryAge().get_score(
        client_data=client_data, history_data=history_data
    )

    assert result == 0


def test_repeater_scoring_rule_credit_history_age_error():
    history_data = None
    client_data = None

    with pytest.raises(ValueError):
        ScoringRuleCreditHistoryAge().get_score(
            client_data=client_data, history_data=history_data
        )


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
    history_data = None
    scoring_sum_rule = get_repeater_scoring_rule()

    result = scoring_sum_rule.get_score(
        client_data=user_data, history_data=history_data
    )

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
    history_data = []  #type: ignore[var-annotated]
    scoring_sum_rule = get_repeater_scoring_rule()

    result = scoring_sum_rule.get_score(
        client_data=user_data, history_data=history_data
    )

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

    # В тесте история кредитов пуста - не будет отказа из-за плохой истории
    result = get_score_product_repeater(products=available_products, score=score, history=[])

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
    result = get_score_product_repeater(products=mock_repeater_product_db, score=score, history=[])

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
        HistoryModel(
            id=0,
            owner_id=0,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 27),
            term_days=120,
            status="open",
            close_date=None,
        ),
        HistoryModel(
            id=1,
            owner_id=1,
            product_name="PrimeCredit",
            amount=150000,
            issue_date=date(2026, 9, 30),
            term_days=120,
            status="closed",
            close_date=date(2027, 9, 30),
        ),
    ]

    result = get_score_product_repeater(products=mock_repeater_product_db, score=score, history=mock_history)

    assert result is None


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
def test_get_repeater_decision_resolver(product, expected, get_mock_settings, monkeypatch):
    def mock_post_history(*args, **kwargs):
        return 201
    monkeypatch.setattr(app.api.scoring.domain.service, "post_history", mock_post_history)

    repeater_decision_resolver = get_repeater_decision_resolver(user_data_settings=get_mock_settings,
                                                                user_data_session=None)

    result = repeater_decision_resolver(product=product,
                                        client_id=0,
                                        phone_number=PhoneNumberSchema(phone_number="70123456789"),
                                        endpoint_data=None)

    assert result is expected
