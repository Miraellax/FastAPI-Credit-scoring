import pytest

from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.schema import UserDataBase as UserDataBaseSchema
from app.api.scoring.schema import EmploymentType


@pytest.mark.parametrize(
    "phone_number, expected",
    (
        pytest.param("7abo4567890", ValueError, id="not_all_digits"),
        pytest.param("7", ValueError, id="incorrect_length_below_11"),
        pytest.param("712345678901", ValueError, id="incorrect_length_above_11"),
        pytest.param("10000000000", ValueError, id="incorrect_first_digit"),
    ),
)
def test_phone_number_validation(phone_number, expected):
    with pytest.raises(expected):
        PhoneNumberSchema(phone_number=phone_number)


def test_phone_number_validation_correct():
    PhoneNumberSchema(phone_number="71234567890")


def test_user_data_age_validation_negative_error():
    with pytest.raises(ValueError):
        UserDataBaseSchema(
            phone=PhoneNumberSchema(phone_number="70123456789"),
            age=-1,
            monthly_income=10000,
            employment_type=EmploymentType.FREELANCE.value,
            has_property=True,
        )


def test_user_data_age_validation_succesful():
    UserDataBaseSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=1,
        monthly_income=10000,
        employment_type=EmploymentType.FREELANCE.value,
        has_property=True,
    )
