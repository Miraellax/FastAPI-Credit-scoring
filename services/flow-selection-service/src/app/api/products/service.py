from collections.abc import Callable
from typing import Annotated

from fastapi import Depends

from ...database import (
    get_db_clients_connection,
    get_db_products_pioneer_connection,
    get_db_products_repeater_connection,
)
from .dao import get_all_products, get_client_id_by_number, post_client
from .models import Client as ClientModel
from .models import Product as ProductModel
from .schema import ClientCreate as ClientCreateSchema
from .schema import FlowType
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema


def get_flow_resolver(
    clients: Annotated[list[ClientModel], Depends(get_db_clients_connection)],
) -> Callable[[PhoneNumberSchema], FlowType]:
    def resolve_flow(phone_number: PhoneNumberSchema) -> FlowType:
        # Проверка наличия клиента в бд
        client_id = get_client_id_by_number(db=clients, phone_number=phone_number)

        # Определение типа клиента
        if client_id == -1:
            flow_type = FlowType.PIONEER
            new_client = ClientCreateSchema(phone_number=phone_number.phone_number)
            post_client(db=clients, client=new_client)
        else:
            flow_type = FlowType.REPEATER

        return flow_type

    return resolve_flow


def get_get_flow_products(
    products_pioneer: Annotated[
        list[ProductModel], Depends(get_db_products_pioneer_connection)
    ],
    products_repeater: Annotated[
        list[ProductModel], Depends(get_db_products_repeater_connection)
    ],
) -> Callable[[FlowType], list[ProductSchema]]:
    def get_flow_products(flow_type: FlowType) -> list[ProductSchema]:
        # Определение списка продуктов
        if flow_type is FlowType.PIONEER:
            product_models = get_all_products(products_pioneer)
            return [ProductSchema.model_validate(p) for p in product_models]
        if flow_type is FlowType.REPEATER:
            product_models = get_all_products(products_repeater)
            return [ProductSchema.model_validate(p) for p in product_models]
        raise TypeError(f'Тип потока "{flow_type}" не поддерживается')

    return get_flow_products
