from collections.abc import Callable
from typing import Annotated

from fastapi import Depends

from ...database import get_db_clients_connection, get_db_products_connection
from .dao import get_all_products, get_client_id_by_number, post_client
from .schema import Client as ClientSchema
from .schema import FlowType
from .schema import PhoneNumber as PhoneNumberSchema
from .schema import Product as ProductSchema


def get_flow_resolver(
    clients: Annotated[list[ClientSchema], Depends(get_db_clients_connection)],
) -> Callable[[PhoneNumberSchema], FlowType]:
    def resolve_flow(phone_number: PhoneNumberSchema) -> FlowType:
        # Проверка наличия клиента в бд
        client_id = get_client_id_by_number(db=clients, phone_number=phone_number)

        # Определение типа клиента
        if client_id == -1:
            flow_type = FlowType.PIONEER
            post_client(db=clients, phone_number=phone_number.phone_number)
        else:
            flow_type = FlowType.REPEATER

        return flow_type

    return resolve_flow


def get_get_flow_products(
    products: Annotated[list[ProductSchema], Depends(get_db_products_connection)],
) -> Callable[[FlowType], list[ProductSchema]]:
    def get_flow_products(flow_type: FlowType) -> list[ProductSchema]:
        # Определение списка продуктов
        if flow_type is FlowType.PIONEER:
            return get_all_products(products)
        if flow_type is FlowType.REPEATER:
            return []
        raise TypeError(f'Тип потока "{flow_type}" не поддерживается')

    return get_flow_products
