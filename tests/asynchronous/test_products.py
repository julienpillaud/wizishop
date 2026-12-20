import json

import pytest
from pydantic import JsonValue

from tests.server import FakeWiziShop
from wizishop import (
    AsyncWiziShopClient,
    ProductCreate,
    ProductStatus,
    ProductUpdate,
    ProductVisibility,
    SortableField,
)
from wizishop.entities.product import DEFAULT_PAGINATION_LIMIT


@pytest.mark.anyio
async def test_get_products(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.products.get_all()

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT


@pytest.mark.anyio
async def test_get_products_with_limit(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.products.get_all(limit=1)

    assert products
    assert products.page == 1
    assert products.limit == 1
    assert len(products.results) == 1


@pytest.mark.anyio
async def test_get_products_with_status(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.products.get_all(status=ProductStatus.VISIBLE)

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT
    assert all(product.status == "visible" for product in products.results)


@pytest.mark.anyio
async def test_get_products_with_sort(aclient: AsyncWiziShopClient) -> None:
    products = await aclient.products.get_all(sort=SortableField.ID)

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT
    assert products.results[0].id < products.results[1].id


@pytest.mark.anyio
async def test_get_product(aclient: AsyncWiziShopClient) -> None:
    product = (await aclient.products.get_all(limit=1)).results[0]

    detail = await aclient.products.get(product_id=int(product.id))

    assert detail.id == int(product.id)
    assert detail.sku == product.sku
    assert detail.quantity == product.stock
    assert detail.status == product.status


@pytest.mark.anyio
async def test_set_visibility(
    server: FakeWiziShop, afake_client: AsyncWiziShopClient
) -> None:
    server.respond_text("Product updated")

    await afake_client.products.set_visibility(
        product_id=3370,
        visibility=ProductVisibility.HIDDEN,
    )

    request = server.requests[0]
    assert request.method == "PUT"
    assert (
        str(request.url)
        == "https://api.wizishop.com/v3/shops/151900/products/3370/visibility/hidden"
    )


@pytest.mark.anyio
async def test_update(
    server: FakeWiziShop,
    afake_client: AsyncWiziShopClient,
    product: JsonValue,
) -> None:
    server.respond(product)

    await afake_client.products.update(product_id=3370, data=ProductUpdate(name="NEW"))

    get, put = server.requests
    assert get.method == "GET"
    assert put.method == "PUT"
    assert str(put.url) == "https://api.wizishop.com/v3/shops/151900/products/3370"
    assert json.loads(put.content) == {
        "sku": "01a17da2dfe0771d9456b831128293a0",
        "name": "NEW",
        "tax": 20,
        "price_tax_excluded": 4.58,
        "quantity": 0,
        "visible": False,
        "status": "hidden",
        "product_advanced_option": {"badge_id": None, "bundle": False},
    }


@pytest.mark.anyio
async def test_create(server: FakeWiziShop, afake_client: AsyncWiziShopClient) -> None:
    response: dict[str, JsonValue] = {
        "id": 3370,
        "sku": "01a17da2dfe0771d9456b831128293a0",
        "name": "TEST",
        "tax": 20,
        "price_tax_excluded": 4.58,
        "quantity": 0,
        "visible": True,
    }
    server.respond(response)
    data = ProductCreate(
        sku="01a17da2dfe0771d9456b831128293a0",
        name="TEST",
        tax=20,
        price_tax_excluded=4.58,
        quantity=0,
        category_id=482,
        other_categories_id=[356],
        ean13="3760000000017",
    )

    created = await afake_client.products.create(data=data)

    request = server.requests[0]
    assert request.method == "POST"
    assert str(request.url) == "https://api.wizishop.com/v3/shops/151900/products"
    assert json.loads(request.content) == {
        "sku": "01a17da2dfe0771d9456b831128293a0",
        "name": "TEST",
        "tax": 20,
        "price_tax_excluded": 4.58,
        "quantity": 0,
        "category_id": 482,
        "other_categories_id": [356],
        "ean13": "3760000000017",
    }
    assert created.id == response["id"]
