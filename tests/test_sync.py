from wizishop import WiziShopClient
from wizishop.entities.product import DEFAULT_PAGINATION_LIMIT


def test_get_products(client: WiziShopClient) -> None:
    products = client.get_products()

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT


def test_get_products_with_limit(client: WiziShopClient) -> None:
    products = client.get_products(limit=1)

    assert products
    assert products.page == 1
    assert products.limit == 1
    assert len(products.results) == 1


def test_get_products_with_status(client: WiziShopClient) -> None:
    products = client.get_products(status="visible")

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT
    assert all(product.status == "visible" for product in products.results)


def test_get_products_with_sort(client: WiziShopClient) -> None:
    products = client.get_products(sort="id")

    assert products
    assert products.page == 1
    assert products.limit == DEFAULT_PAGINATION_LIMIT
    assert len(products.results) == DEFAULT_PAGINATION_LIMIT
    assert products.results[0].id < products.results[1].id
