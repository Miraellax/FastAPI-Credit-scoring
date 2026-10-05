from .models import Client as ClientModel
from .models import Product as ProductModel
from .schema import Client as ClientSchema
from .schema import ClientCreate as ClientCreateSchema
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema


def get_client_id_by_number(
    db: list[ClientModel], phone_number: PhoneNumberSchema
) -> int:
    for client in (ClientSchema.model_validate(client) for client in db):
        # repeater
        if (
            ClientSchema.model_validate(client).phone_number
            == phone_number.phone_number
        ):
            return client.id

    # pioneer
    return -1


def post_client(db: list[ClientModel], client: ClientCreateSchema) -> ClientSchema:
    client_model = ClientModel(id=len(db), phone_number=client.phone_number)

    db.append(client_model)
    return ClientSchema.model_validate(client_model)


def get_all_products(db: list[ProductModel]) -> list[ProductSchema]:
    return [ProductSchema.model_validate(product) for product in db]
