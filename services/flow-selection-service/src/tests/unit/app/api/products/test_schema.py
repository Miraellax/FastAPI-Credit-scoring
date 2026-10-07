import pytest

from app.api.products.schema import PhoneNumber as PhoneNumberSchema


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
