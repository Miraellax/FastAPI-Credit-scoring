import pytest
from datetime import datetime, UTC, timedelta

from src.app.api.scoring.domain.schema import (
    PhoneNumber as PhoneNumberSchema,
    ProductStatuses,
)
from src.app.api.scoring.domain.scoring_rules import (
    ScoringRuleAgePioneer,
    ScoringRuleAgeRepeater,
    ScoringRuleCreditHistoryAge,
    ScoringRuleCreditHistoryAmount,
    ScoringRuleEmploymentType,
    ScoringRuleMonthlyIncome,
    ScoringRuleProperty,
    ScoringRuleAgeRejection,
    ScoringRuleMonthlyIncomeRejection,
    ScoringRuleEmploymentTypeRejection,
    get_pioneer_scoring_rule,
    get_repeater_scoring_rule,
)
from src.app.api.scoring.domain.schema import UserDataBase as UserDataBaseSchema
from src.app.api.scoring.domain.schema import EmploymentType, ProductStatuses
from src.app.api.scoring.domain.schema import History as HistorySchema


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


@pytest.mark.parametrize(
    "scoring_rule",
    (
        pytest.param(ScoringRuleAgePioneer, id="age_pioneer"),
        pytest.param(ScoringRuleAgeRepeater, id="age_repeater"),
        pytest.param(ScoringRuleCreditHistoryAge, id="credit_history_age"),
        pytest.param(ScoringRuleCreditHistoryAmount, id="credit_history_amount"),
        pytest.param(ScoringRuleEmploymentType, id="employment_type"),
        pytest.param(ScoringRuleMonthlyIncome, id="monthly_income"),
        pytest.param(ScoringRuleProperty, id="property"),
        pytest.param(ScoringRuleAgeRejection, id="age_rejection"),
        pytest.param(ScoringRuleMonthlyIncomeRejection, id="monthly_income_rejection"),
        pytest.param(
            ScoringRuleEmploymentTypeRejection, id="employment_type_rejection"
        ),
    ),
)
def test_scoring_rule_age_pioneer_error(scoring_rule):
    history_data = None
    client_data = None

    result = scoring_rule().get_score(
        client_data=client_data, history_data=history_data
    )

    assert result is None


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
    history_data = []  # type: ignore[var-annotated]
    client_data = None

    result = ScoringRuleCreditHistoryAmount().get_score(
        client_data=client_data, history_data=history_data
    )

    assert result == 0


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
    history_data = []  # type: ignore[var-annotated]
    scoring_sum_rule = get_repeater_scoring_rule()

    result = scoring_sum_rule.get_score(
        client_data=user_data, history_data=history_data
    )

    assert result is not None
