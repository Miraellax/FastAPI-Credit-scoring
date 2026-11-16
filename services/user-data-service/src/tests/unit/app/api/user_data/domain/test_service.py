import pytest
from datetime import date

from src.app.api.user_data.domain.schema import PhoneNumber as PhoneNumberSchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import (
    UserDataEditable as UserDataEditableSchema,
)
from src.app.api.user_data.domain.schema import History as HistorySchema
from src.app.api.user_data.domain.schema import UserData as UserDataSchema
from src.app.api.user_data.domain.schema import EmploymentType, ProductStatuses
from src.app.api.user_data.domain.service import (
    get_get_client_by_phone,
    get_get_client_history,
    post_history_data,
    post_profile_data,
    update_loan_set_status_to_closed,
    get_update_profile_data_by_phone,
)
from src.app.api.user_data.storage.repository.base_repository import (
    ClientRepository,
    HistoryRepository,
)


def test_get_get_client_by_number_successful(mock_client_db):
    class MockRepository(ClientRepository):
        def get_client_data_by_phone(self, *args, **kwargs):
            client = mock_client_db[0]
            return UserDataSchema(
                id=client.id,
                phone=PhoneNumberSchema(phone_number=client.phone),
                age=client.age,
                monthly_income=client.monthly_income,
                employment_type=EmploymentType(client.employment_type),
                has_property=client.has_property,
            )

    phone_number = PhoneNumberSchema(phone_number="70000000000")
    get_client_number = get_get_client_by_phone(MockRepository())

    result = get_client_number(phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_get_client_by_number_not_found():
    class MockRepository(ClientRepository):
        def get_client_data_by_phone(self, *args, **kwargs):
            return None

    phone_number = PhoneNumberSchema(phone_number="79900000000")
    get_client_number = get_get_client_by_phone(MockRepository())

    result = get_client_number(phone_number)

    assert result is None


@pytest.mark.parametrize(
    "client_id, expected",
    (
        pytest.param(0, 1, id="successful"),
        pytest.param(3, 0, id="not_found"),
    ),
)
def test_get_get_client_history(mock_history_db, client_id, expected):
    class MockRepository(HistoryRepository):
        def get_history_by_owner_id(self, *args, **kwargs):
            if client_id == 0:
                return [HistorySchema.model_validate(mock_history_db[0])]
            return []

    get_client_history = get_get_client_history(MockRepository())

    result = get_client_history(client_id)

    assert len(result) == expected
    if expected > 0:
        assert isinstance(result[0], HistorySchema)


def test_post_profile_data_successful():
    class MockRepository(ClientRepository):
        def post_client(self, *args, **kwargs):
            return UserDataSchema(
                id=0,
                phone=phone_number,
                age=client.age,
                monthly_income=client.monthly_income,
                employment_type=EmploymentType(client.employment_type),
                has_property=client.has_property,
            )

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")

    result = post_profile_data(MockRepository(), client, phone_number)

    assert isinstance(result, UserDataSchema)


def test_post_profile_data_duplicate_phone_number():
    class MockRepository(ClientRepository):
        uses = 0

        def post_client(self, *args, **kwargs):
            if self.uses == 0:
                self.uses += 1
                return UserDataSchema(
                    id=0,
                    phone=phone_number,
                    age=client.age,
                    monthly_income=client.monthly_income,
                    employment_type=EmploymentType(client.employment_type),
                    has_property=client.has_property,
                )
            raise KeyError

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="71000000000")
    repository = MockRepository()

    with pytest.raises(KeyError):
        post_profile_data(repository, client, phone_number)
        post_profile_data(repository, client, phone_number)


def test_post_history_data_successful():
    class MockRepository(HistoryRepository):
        def post_history(self, *args, **kwargs):
            return history

    history = HistorySchema(
        product_name="PrimeCredit",
        amount=1000,
        issue_date=date(2026, 10, 10),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
        loan_id="loan_70000000000_20261010000000",
        owner_id=0,
    )
    owner_id = 0

    result = post_history_data(MockRepository(), owner_id, history)

    assert isinstance(result, HistorySchema)


def test_post_history_data_duplicate_loan_id():
    class MockRepository(HistoryRepository):
        uses = 0

        def post_history(self, *args, **kwargs):
            if self.uses == 0:
                self.uses += 1
                return history
            raise KeyError()

    history = HistorySchema(
        product_name="PrimeCredit",
        amount=1000,
        issue_date=date(2026, 10, 10),
        term_days=120,
        status=ProductStatuses.OPEN,
        close_date=None,
        loan_id="loan_70000000000_20261010000000",
        owner_id=0,
    )
    owner_id = 0
    repository = MockRepository()

    with pytest.raises(KeyError):
        post_history_data(repository, owner_id, history)
        post_history_data(repository, owner_id, history)


def test_get_update_profile_data_by_phone_successful(mock_client_db):
    class MockRepository(ClientRepository):
        def get_client_data_by_phone(self, *args, **kwargs):
            return mock_client_db[0]

        def update_client(self, *args, **kwargs):
            return UserDataSchema(
                id=0,
                phone=phone_number,
                age=client.age,
                monthly_income=client.monthly_income,
                employment_type=EmploymentType(client.employment_type),
                has_property=client.has_property,
            )

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="70000000000")
    update_profile_data_by_phone = get_update_profile_data_by_phone(MockRepository())

    result = update_profile_data_by_phone(client, phone_number)

    assert isinstance(result, UserDataSchema)


def test_get_update_profile_data_by_phone_not_found():
    class MockRepository(ClientRepository):
        def update_client(self, *args, **kwargs):
            raise KeyError()

    client = UserDataEditableSchema(
        age=20,
        monthly_income=1000,
        employment_type=EmploymentType.FREELANCE,
        has_property=True,
    )
    phone_number = PhoneNumberSchema(phone_number="79000000000")
    update_profile_data_by_phone = get_update_profile_data_by_phone(MockRepository())

    with pytest.raises(KeyError):
        update_profile_data_by_phone(client, phone_number)


def test_update_loan_set_status_to_closed_successful(mock_history_db):
    class MockRepository(HistoryRepository):
        def update_history_set_status_to_closed(self, *args, **kwargs):
            return HistorySchema.model_validate(mock_history_db[0])

    close_date = date(2027, 9, 10)
    loan_id = "loan_70000000000_20260927000000"

    result = update_loan_set_status_to_closed(MockRepository(), loan_id, close_date)

    assert isinstance(result, HistorySchema)


def test_update_loan_set_status_to_closed_not_found():
    class MockRepository(HistoryRepository):
        def update_history_set_status_to_closed(self, *args, **kwargs):
            raise KeyError()

    close_date = date(2027, 9, 10)
    loan_id = "loan_not_found"

    with pytest.raises(KeyError):
        update_loan_set_status_to_closed(MockRepository(), loan_id, close_date)
