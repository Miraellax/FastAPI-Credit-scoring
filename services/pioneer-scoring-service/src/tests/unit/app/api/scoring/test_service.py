import pytest

from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.service import (
    ScoringRuleAge,
    ScoringRuleEmploymentType,
    ScoringRuleMonthlyIncome,
    ScoringRuleProperty,
    ScoringDecisionType,
    get_pioneer_scoring_rule,
    get_get_score_product,
    get_pioneer_decision_resolver,
)
from app.api.scoring.schema import UserDataBase as UserDataBaseSchema
from app.api.scoring.schema import EmploymentType
from app.api.scoring.models import Product as ProductModel


@pytest.mark.parametrize(
    "age, expected",
    (
        pytest.param(0, None, id="lower_none"),
        pytest.param(15, None, id="middle_none"),
        pytest.param(17, None, id="higher_none"),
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
def test_scoring_rule_age(age, expected):
    user_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=age,
        monthly_income=10000,
        employment_type="Freelance",
        has_property=True,
    )

    result = ScoringRuleAge().get_score(user_data)

    assert result == expected


@pytest.mark.parametrize(
    "monthly_income, expected",
    (
        pytest.param(0, None, id="lower_none"),
        pytest.param(5000, None, id="middle_none"),
        pytest.param(9999, None, id="higher_none"),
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
        employment_type="Freelance",
        has_property=True,
    )

    result = ScoringRuleMonthlyIncome().get_score(user_data)

    assert result == expected


@pytest.mark.parametrize(
    "employment_type, expected",
    (
        pytest.param(EmploymentType.UNEMPLOYED, None, id="unemployed_none"),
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
        employment_type="Freelance",
        has_property=has_property,
    )

    result = ScoringRuleProperty().get_score(user_data)

    assert result == expected


@pytest.mark.parametrize(
    "user_data",
    (
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=5,
                monthly_income=10000,
                employment_type="Freelance",
                has_property=True,
            ),
            id="age",
        ),
        pytest.param(
            UserDataBaseSchema(
                phone=PhoneNumberSchema(phone_number="70123456789"),
                age=5,
                monthly_income=0,
                employment_type="Freelance",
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
        employment_type="Freelance",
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
def test_get_score_product_empty_products(score, expected):
    available_products = []  # type: ignore[var-annotated]
    get_score_product = get_get_score_product()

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
def test_get_score_product_all_products(score, expected):
    available_products = [
        ProductModel(
            id=0,
            name="MicroLoan",
            max_amount=3000000,
            term_days=30,
            interest_rate_daily=2.0,
        ),
        ProductModel(
            id=1,
            name="QuickMoney",
            max_amount=1500000,
            term_days=15,
            interest_rate_daily=2.5,
        ),
        ProductModel(
            id=2,
            name="ConsumerLoan",
            max_amount=50000000,
            term_days=90,
            interest_rate_daily=1.5,
        ),
    ]
    get_score_product = get_get_score_product()

    result = get_score_product(products=available_products, score=score)

    assert result.name == expected


@pytest.mark.parametrize(
    "score, expected",
    (
        pytest.param(None, None, id="none"),
        pytest.param(4, None, id="higher_edge"),
    ),
)
def test_get_score_product_all_products_rejected(score, expected):
    available_products = [
        ProductModel(
            id=0,
            name="MicroLoan",
            max_amount=3000000,
            term_days=30,
            interest_rate_daily=2.0,
        ),
        ProductModel(
            id=1,
            name="QuickMoney",
            max_amount=1500000,
            term_days=15,
            interest_rate_daily=2.5,
        ),
        ProductModel(
            id=2,
            name="ConsumerLoan",
            max_amount=50000000,
            term_days=90,
            interest_rate_daily=1.5,
        ),
    ]
    get_score_product = get_get_score_product()

    result = get_score_product(products=available_products, score=score)

    assert result is None


# no product = rejected / yes product = accepted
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
def test_get_pioneer_decision_resolver(product, expected, mock_pioneer_client_db):
    client_data = UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type=EmploymentType.UNEMPLOYED,
        has_property=True,
    )
    pioneer_decision_resolver = get_pioneer_decision_resolver(mock_pioneer_client_db)

    result = pioneer_decision_resolver(product=product, client_data=client_data)

    assert result is expected
