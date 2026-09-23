from .schema import (Client as ClientSchema,
                     PhoneNumber as PhoneNumberSchema,
                     Product as ProductSchema)


def get_client_id_by_number(db: list[ClientSchema], phone_number: PhoneNumberSchema) -> int:
    for client in (ClientSchema.model_validate(client) for client in db):
        # repeater
        if ClientSchema.model_validate(client).phone_number == phone_number.phone_number:
            return client.id
        
    # pioneer
    return -1
        
def post_client(db: list[ClientSchema], phone_number: str) -> ClientSchema | None:
    new_client = ClientSchema(id=len(db),
                              phone_number=phone_number)
    
    db.append(new_client)
    return new_client

def get_all_products(db: list[ProductSchema]) -> list[ProductSchema]:
    return db