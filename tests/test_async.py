import pytest

from wizishop import AsyncWiziShopClient
from wizishop.entities.product import DEFAULT_PAGINATION_LIMIT


@pytest.mark.asyncio
async def test_get_products(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.get_products()

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT


@pytest.mark.asyncio
async def test_get_products_with_limit(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.get_products(limit=1)

    assert products
    assert products.page == 1
    assert products.limit == 1
    assert len(products.results) == 1


@pytest.mark.asyncio
async def test_get_products_with_status(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.get_products(status="visible")

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT
    assert all(product.status == "visible" for product in products.results)


@pytest.mark.asyncio
async def test_get_products_with_sort(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.get_products(sort="id")

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT
    assert products.results[0].id < products.results[1].id
