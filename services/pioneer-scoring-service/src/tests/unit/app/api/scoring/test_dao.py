import pytest

from app.api.scoring.schema import UserDataCreate as UserDataCreateSchema
from app.api.scoring.schema import PhoneNumber as PhoneNumberSchema
from app.api.scoring.dao import post_pioneer_client
from app.api.scoring.models import PioneerClient as PioneerClientModel


def test_post_pioneer_client_successful(mock_pioneer_client_db):
    new_client = UserDataCreateSchema(
        phone=PhoneNumberSchema(phone_number="70123456789"),
        age=20,
        monthly_income=10000,
        employment_type="Freelance",
        has_property=True,
    )
    result = post_pioneer_client(db=mock_pioneer_client_db, client=new_client)

    assert isinstance(result, PioneerClientModel)
