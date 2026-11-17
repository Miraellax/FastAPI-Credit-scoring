import pytest
from datetime import date
from sqlalchemy.exc import IntegrityError

from src.app.api.products.domain.schema import Product as ProductSchema
from src.app.api.products.domain.schema import FlowType
from src.app.api.products.storage.repository import get_product_repository
from src.app.api.products.storage.repository.base_repository import ProductRepository
from src.app.api.products.storage.repository.sqlalchemy_repository import (
    SQLAlchemyProductRepository,
)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "flow_type, expected",
    (
        pytest.param(
            FlowType("Repeater"),
            3,
            id="repeater",
        ),
        pytest.param(
            FlowType("Pioneer"),
            3,
            id="pioneer",
        ),
    ),
)
async def test_get_products_by_flow_type_successful(
    create_and_delete_database, get_mock_db, flow_type, expected
):
    mock_repository = SQLAlchemyProductRepository(db=get_mock_db)
    result = await mock_repository.get_products_by_flow_type(flow_type=flow_type)

    assert isinstance(result[0], ProductSchema)
    assert len(result) == expected


@pytest.mark.asyncio
async def test_get_products_by_flow_type_error_unknown_flow_type(
    create_and_delete_database, get_mock_db
):
    mock_repository = SQLAlchemyProductRepository(db=get_mock_db)
    with pytest.raises(ValueError):
        await mock_repository.get_products_by_flow_type(flow_type=FlowType("unknown"))  # pyright: ignore[reportArgumentType]


@pytest.mark.asyncio
async def test_get_flow_types_dict(
    create_and_delete_database,
    get_mock_db,
):
    mock_repository = SQLAlchemyProductRepository(db=get_mock_db)
    result = await mock_repository.get_flow_types_dict()

    assert len(result) == 2
    for ft_value, ft_id in result.items():
        assert FlowType(ft_value)
