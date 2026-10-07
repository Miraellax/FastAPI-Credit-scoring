from .models import PioneerClient as PioneerClientModel
from .schema import UserDataCreate as UserDataCreateSchema


def post_pioneer_client(
    db: list[PioneerClientModel], client: UserDataCreateSchema
) -> PioneerClientModel:
    client_model = PioneerClientModel(
        id=len(db),
        phone=client.phone.phone_number,
        age=client.age,
        monthly_income=client.monthly_income,
        employment_type=client.employment_type.value,
        has_property=client.has_property,
    )

    db.append(client_model)
    return client_model
